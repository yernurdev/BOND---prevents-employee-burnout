package gateway

import (
	"context"
	"net/http"
	"strconv"
	"time"

	"github.com/gin-gonic/gin"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

const maxTrendDays = 90 // we don't promise to keep more (NFR-05)

func (g *Gateway) trend(c *gin.Context) {
	to, days, ok := trendParams(c)
	if !ok {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	list, err := g.telemetry.Trend(ctx, caller(c).Subject, to, days)
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, gin.H{"days": list})
}

func (g *Gateway) windows(c *gin.Context) {
	date, ok := dateParam(c, "date")
	if !ok {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	list, err := g.telemetry.Windows(ctx, caller(c).Subject, date)
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, gin.H{"windows": list})
}

func trendParams(c *gin.Context) (to telemetry.Date, days int, ok bool) {
	if to, ok = dateParam(c, "to"); !ok {
		return to, 0, false
	}
	days, err := strconv.Atoi(c.DefaultQuery("days", "30"))
	if err != nil || days < 1 || days > maxTrendDays {
		fail(c, http.StatusBadRequest, "invalid_days")
		return to, 0, false
	}
	return to, days, true
}

func dateParam(c *gin.Context, name string) (telemetry.Date, bool) {
	t, err := time.Parse(time.DateOnly, c.Query(name))
	if err != nil {
		fail(c, http.StatusBadRequest, "invalid_date")
		return telemetry.Date{}, false
	}
	return telemetry.Date{Time: t}, true
}
