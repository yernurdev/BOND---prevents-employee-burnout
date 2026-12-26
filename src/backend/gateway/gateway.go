// Package gateway is the HTTP API, the only entry point for the agent and the dashboard.
// It uses only the "gateway" database schema and calls the other packages for their data.
package gateway

import (
	"context"
	"log/slog"
	"net/http"
	"runtime/debug"
	"slices"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"

	"github.com/yernurdev/bond/src/backend/config"
	"github.com/yernurdev/bond/src/backend/tasks"
	"github.com/yernurdev/bond/src/backend/telemetry"
)

type Gateway struct {
	cfg       config.Config
	pool      *pgxpool.Pool
	telemetry *telemetry.Service
	tasks     *tasks.Service
}

func New(cfg config.Config, pool *pgxpool.Pool, tel *telemetry.Service, tsk *tasks.Service) *Gateway {
	return &Gateway{cfg: cfg, pool: pool, telemetry: tel, tasks: tsk}
}

// Handler returns the routes of the service.
func (g *Gateway) Handler() http.Handler {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.HandleMethodNotAllowed = true
	r.Use(logRequests, gin.CustomRecoveryWithWriter(nil, recovered), cors(g.cfg.CORSOrigins))
	r.NoRoute(func(c *gin.Context) { fail(c, http.StatusNotFound, "not_found") })
	r.NoMethod(func(c *gin.Context) { fail(c, http.StatusMethodNotAllowed, "method_not_allowed") })

	r.GET("/healthz", g.health)

	r.POST("/api/v1/auth/login", g.login)
	r.POST("/api/v1/auth/refresh", g.refresh)
	r.POST("/api/v1/auth/logout", g.logout)
	r.POST("/api/v1/devices/link", g.newDeviceLink)
	r.POST("/api/v1/devices/pair", g.pairDevice)
	r.POST("/api/v1/devices/token", g.deviceToken)

	// Every other endpoint of docs/architecture.md, section 4, goes here and needs a token (NFR-12).
	api := r.Group("/api/v1", g.authenticate)
	api.GET("/me", g.me)
	api.POST("/me/agent", g.agentCheckIn)
	api.POST("/batches", g.receiveBatch)

	people := api.Group("", peopleOnly)
	people.GET("/me/summary", g.summary)
	people.GET("/me/trend", g.trend)
	people.GET("/me/windows", g.windows)
	people.GET("/me/collection", g.getCollection)
	people.PUT("/me/collection", g.setCollection)
	people.DELETE("/me/data", g.deleteData)
	people.POST("/devices/approve", g.approveDevice)
	people.GET("/team/trend", g.requireRole("manager", "hr_admin"), g.teamTrend)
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

// cors lets the dashboard call the API from another origin. Only the refresh token is a cookie.
func cors(origins []string) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Header("Vary", "Origin")
		origin := c.GetHeader("Origin")
		if !slices.Contains(origins, origin) {
			return
		}
		c.Header("Access-Control-Allow-Origin", origin)
		c.Header("Access-Control-Allow-Credentials", "true")
		if c.Request.Method == http.MethodOptions {
			c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE")
			c.Header("Access-Control-Allow-Headers", "Authorization, Content-Type")
			c.Header("Access-Control-Max-Age", "600")
			c.AbortWithStatus(http.StatusNoContent)
		}
	}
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
	switch c.FullPath() {
	case "/healthz":
		return // a failure is logged in health
	case "/api/v1/me/agent", "/api/v1/devices/pair":
		if c.Writer.Status() < 300 {
			return // every few seconds
		}
	}
	slog.Info("request", "method", c.Request.Method, "route", c.FullPath(),
		"status", c.Writer.Status(), "ms", time.Since(start).Milliseconds())
}
