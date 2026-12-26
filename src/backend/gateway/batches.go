package gateway

import (
	"bytes"
	"context"
	_ "embed"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/santhosh-tekuri/jsonschema/v6"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

// maxBatchBytes is several times more than a full day of 288 windows.
const maxBatchBytes = 1 << 20

// A copy of schemas/batch.v1.schema.json: go:embed and the Docker build cannot read files
// outside this module. TestSchemaCopy fails if the two files differ.
//
//go:embed batch.v1.schema.json
var batchSchemaJSON []byte

var batchSchema = compileBatchSchema()

// compileBatchSchema panics on a broken schema: the file is part of the program.
func compileBatchSchema() *jsonschema.Schema {
	const name = "batch.v1.schema.json"
	doc, err := jsonschema.UnmarshalJSON(bytes.NewReader(batchSchemaJSON))
	if err != nil {
		panic(err)
	}
	c := jsonschema.NewCompiler()
	if err := c.AddResource(name, doc); err != nil {
		panic(err)
	}
	return c.MustCompile(name)
}

// receiveBatch answers 202 only after the batch is stored, so the agent can delete its copy (ADR-004).
func (g *Gateway) receiveBatch(c *gin.Context) {
	body, err := io.ReadAll(http.MaxBytesReader(c.Writer, c.Request.Body, maxBatchBytes))
	if err != nil {
		fail(c, http.StatusBadRequest, "invalid_batch")
		return
	}
	// The reason is not logged or sent back: it can quote what the client sent (NFR-01).
	batch, err := parseBatch(body)
	if err != nil {
		fail(c, http.StatusBadRequest, "invalid_batch")
		return
	}
	if batch.UserID != caller(c).Subject {
		fail(c, http.StatusForbidden, "not_your_batch")
		return
	}

	ctx, cancel := context.WithTimeout(c.Request.Context(), 10*time.Second)
	defer cancel()
	stopped, err := g.isStopped(ctx, batch.UserID)
	if err != nil {
		databaseError(c, err)
		return
	}
	if stopped {
		fail(c, http.StatusConflict, "collection_stopped")
		return
	}
	saved, err := g.telemetry.SaveBatch(ctx, batch)
	if err != nil {
		databaseError(c, err)
		return
	}
	status := "saved"
	if !saved {
		status = "duplicate"
	}
	c.JSON(http.StatusAccepted, gin.H{"status": status})
}

// parseBatch checks the batch against the schema and the rules that a schema cannot express (NFR-03).
func parseBatch(body []byte) (telemetry.Batch, error) {
	var batch telemetry.Batch
	var doc any
	if err := json.Unmarshal(body, &doc); err != nil {
		return batch, err
	}
	if err := batchSchema.Validate(doc); err != nil {
		return batch, err
	}
	// Decode the checked document, not the body. With a repeated key in the body the two could differ.
	// It also turns 241.0, a valid integer in JSON Schema, into 241, which Go accepts as an int.
	checked, err := json.Marshal(doc)
	if err != nil {
		return batch, err
	}
	if err := json.Unmarshal(checked, &batch); err != nil {
		return batch, err // a date that does not exist, such as 31 February
	}
	for _, w := range batch.Windows {
		if !onLocalDay(w.Start, batch.Day.Date.Time) {
			return batch, errors.New("a window is not on day.date")
		}
	}
	return batch, nil
}

// onLocalDay tells if the UTC time can be on the local date. The batch has no time zone,
// so every offset that exists is accepted, from UTC-12 to UTC+14.
func onLocalDay(t, date time.Time) bool {
	return !t.Before(date.Add(-14*time.Hour)) && t.Before(date.Add((24+12)*time.Hour))
}
