// Package gateway is the HTTP API, the only entry point for the agent and the dashboard.
// It uses only the "gateway" database schema and calls the other packages for their data.
package gateway

import (
	"context"
	"log/slog"
	"net/http"
	"runtime/debug"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/tasks"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

type Gateway struct {
	pool      *pgxpool.Pool
	telemetry *telemetry.Service
	tasks     *tasks.Service
}

func New(pool *pgxpool.Pool, tel *telemetry.Service, tsk *tasks.Service) *Gateway {
	return &Gateway{pool: pool, telemetry: tel, tasks: tsk}
}

// Handler returns the routes of the service.
func (g *Gateway) Handler() http.Handler {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.HandleMethodNotAllowed = true
	r.Use(logRequests, gin.CustomRecoveryWithWriter(nil, recovered))
	r.NoRoute(func(c *gin.Context) { fail(c, http.StatusNotFound, "not_found") })
	r.NoMethod(func(c *gin.Context) { fail(c, http.StatusMethodNotAllowed, "method_not_allowed") })

	r.GET("/healthz", g.health)

	// The endpoints of docs/architecture.md, section 4, go under r.Group("/api/v1").
	return r
}

func (g *Gateway) health(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 2*time.Second)
	defer cancel()
	if err := g.pool.Ping(ctx); err != nil {
		slog.Error("health: database", "err", err)
		fail(c, http.StatusServiceUnavailable, "database_unavailable")
		return
	}
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// fail answers with {"error": code}. All endpoints use it, so clients read one format.
func fail(c *gin.Context, status int, code string) {
	c.AbortWithStatusJSON(status, gin.H{"error": code})
}

func recovered(c *gin.Context, err any) {
	slog.Error("panic", "err", err, "stack", string(debug.Stack()))
	fail(c, http.StatusInternalServerError, "internal")
}

// logRequests writes the route, not the URL, and no IP address, headers or body:
// they can hold personal data (docs/privacy-data-flow.md).
func logRequests(c *gin.Context) {
	start := time.Now()
	c.Next()
	if c.FullPath() == "/healthz" {
		return // Docker calls it every few seconds; a failure is logged in health
	}
	slog.Info("request", "method", c.Request.Method, "route", c.FullPath(),
		"status", c.Writer.Status(), "ms", time.Since(start).Milliseconds())
}
