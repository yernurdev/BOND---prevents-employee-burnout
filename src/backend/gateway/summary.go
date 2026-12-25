package gateway

import (
	"context"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

// summary returns a day of the caller. There is no way to ask for another person (FR-23).
func (g *Gateway) summary(c *gin.Context) {
	var date *telemetry.Date
	if s, ok := c.GetQuery("date"); ok {
		t, err := time.Parse(time.DateOnly, s)
		if err != nil {
			fail(c, http.StatusBadRequest, "invalid_date")
			return
		}
		date = &telemetry.Date{Time: t}
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	sum, err := g.telemetry.Summary(ctx, caller(c).Subject, date)
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, sum)
}
