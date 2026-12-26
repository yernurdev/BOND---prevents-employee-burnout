package gateway

import (
	"context"
	"errors"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5"
)

// the agent checks in every 3 seconds, a few misses are fine
const agentOnlineSeconds = 15

type collection struct {
	Stopped         bool `json:"stopped"`
	AgentOnline     bool `json:"agent_online"`
	AgentCollecting bool `json:"agent_collecting"`
}

const collectionColumns = `collection_stopped,
	coalesce(agent_seen_at > now() - make_interval(secs => $2), false), agent_collecting`

func (g *Gateway) getCollection(c *gin.Context) {
	g.answerCollection(c, `SELECT `+collectionColumns+` FROM gateway.users WHERE pseudo_user_id = $1`)
}

// setCollection is the stop button (FR-34).
func (g *Gateway) setCollection(c *gin.Context) {
	var in struct {
		Stopped *bool `json:"stopped" binding:"required"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	g.answerCollection(c, `UPDATE gateway.users SET collection_stopped = $3 WHERE pseudo_user_id = $1
		RETURNING `+collectionColumns, *in.Stopped)
}

// agentCheckIn: the agent says it is alive and hears back if it has to stop.
func (g *Gateway) agentCheckIn(c *gin.Context) {
	var in struct {
		Collecting *bool `json:"collecting" binding:"required"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	g.answerCollection(c, `UPDATE gateway.users SET agent_seen_at = now(), agent_collecting = $3
		WHERE pseudo_user_id = $1 RETURNING `+collectionColumns, *in.Collecting)
}

func readSmallBody(c *gin.Context, in any) bool {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 4096)
	if err := c.ShouldBindJSON(in); err != nil {
		fail(c, http.StatusBadRequest, "invalid_request")
		return false
	}
	return true
}

func (g *Gateway) answerCollection(c *gin.Context, query string, args ...any) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	var state collection
	err := g.pool.QueryRow(ctx, query, append([]any{caller(c).Subject, agentOnlineSeconds}, args...)...).
		Scan(&state.Stopped, &state.AgentOnline, &state.AgentCollecting)
	if errors.Is(err, pgx.ErrNoRows) {
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, state)
}

func (g *Gateway) isStopped(ctx context.Context, userID string) (stopped bool, err error) {
	err = g.pool.QueryRow(ctx, `SELECT EXISTS (SELECT FROM gateway.users
		WHERE pseudo_user_id = $1 AND collection_stopped)`, userID).Scan(&stopped)
	return stopped, err
}
