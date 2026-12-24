// Contract test: the batch schema accepts every valid example and rejects
// every invalid one. The Python test in tests/contract/python reads the same
// files and must give the same result.
//
// Run: cd tests/contract/go && go test ./...
package contract

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/santhosh-tekuri/jsonschema/v6"
)

var (
	schemaPath  = filepath.Join("..", "..", "..", "schemas", "batch.v1.schema.json")
	examplesDir = filepath.Join("..", "..", "..", "schemas", "examples", "batch")
)

func compileSchema(t *testing.T) *jsonschema.Schema {
	t.Helper()
	abs, err := filepath.Abs(schemaPath)
	if err != nil {
		t.Fatal(err)
	}
	c := jsonschema.NewCompiler()
	c.DefaultDraft(jsonschema.Draft2020)
	// Compile also checks the schema against the draft 2020-12 meta-schema.
	sch, err := c.Compile(abs)
	if err != nil {
		t.Fatalf("schema does not compile: %v", err)
	}
	return sch
}

func examples(t *testing.T, kind string) []string {
	t.Helper()
	files, err := filepath.Glob(filepath.Join(examplesDir, kind, "*.json"))
	if err != nil {
		t.Fatal(err)
	}
	if len(files) == 0 {
		t.Fatalf("no %s examples in %s", kind, filepath.Join(examplesDir, kind))
	}
	return files
}

func load(t *testing.T, path string) any {
	t.Helper()
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	// UnmarshalJSON keeps numbers exact (json.Number), as the validator expects.
	v, err := jsonschema.UnmarshalJSON(bytes.NewReader(data))
	if err != nil {
		t.Fatalf("%s is not valid JSON: %v", path, err)
	}
	return v
}

func name(path string) string {
	return strings.TrimSuffix(filepath.Base(path), ".json")
}

func TestValidExamplesAreAccepted(t *testing.T) {
	sch := compileSchema(t)
	for _, path := range examples(t, "valid") {
		t.Run(name(path), func(t *testing.T) {
			if err := sch.Validate(load(t, path)); err != nil {
				t.Errorf("must be accepted:\n%v", err)
			}
		})
	}
}

func TestInvalidExamplesAreRejected(t *testing.T) {
	sch := compileSchema(t)
	for _, path := range examples(t, "invalid") {
		t.Run(name(path), func(t *testing.T) {
			if err := sch.Validate(load(t, path)); err == nil {
				t.Errorf("%s was accepted but must be rejected", filepath.Base(path))
			}
		})
	}
}
