package gateway

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"errors"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5"
)

const (
	refreshCookie = "bond_refresh"
	refreshPath   = "/api/v1/auth" // the cookie goes only to these endpoints
)

func (g *Gateway) startSession(ctx context.Context, c *gin.Context, userID string) error {
	token := rand.Text() + rand.Text()
	hash := sha256.Sum256([]byte(token))
	// expired rows go away here, so no cleanup job is needed
	_, err := g.pool.Exec(ctx, `WITH old AS (
			DELETE FROM gateway.refresh_tokens WHERE expires_at < now()
		)
		INSERT INTO gateway.refresh_tokens (token_hash, user_id, expires_at)
		SELECT $1, id, $2 FROM gateway.users WHERE pseudo_user_id = $3`,
		hash[:], time.Now().Add(g.cfg.RefreshTTL), userID)
	if err == nil {
		setRefreshCookie(c, token, int(g.cfg.RefreshTTL.Seconds()))
	}
	return err
}

func (g *Gateway) refresh(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	token, err := c.Cookie(refreshCookie)
	if err != nil {
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	hash := sha256.Sum256([]byte(token))
	var userID, role string
	err = g.pool.QueryRow(ctx, `SELECT pseudo_user_id, role
		FROM gateway.refresh_tokens t JOIN gateway.users u ON u.id = t.user_id
		WHERE token_hash = $1 AND expires_at > now()`, hash[:]).Scan(&userID, &role)
	if errors.Is(err, pgx.ErrNoRows) {
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	if err != nil {
		databaseError(c, err)
		return
	}
	g.sendToken(c, userID, role)
}

func (g *Gateway) logout(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	token, err := c.Cookie(refreshCookie)
	if err != nil {
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	hash := sha256.Sum256([]byte(token))
	if _, err := g.pool.Exec(ctx, `DELETE FROM gateway.refresh_tokens WHERE token_hash = $1`, hash[:]); err != nil {
		databaseError(c, err)
		return
	}
	setRefreshCookie(c, "", -1)
	c.Status(http.StatusNoContent)
}

func setRefreshCookie(c *gin.Context, value string, maxAge int) {
	http.SetCookie(c.Writer, &http.Cookie{
		Name: refreshCookie, Value: value, Path: refreshPath, MaxAge: maxAge,
		HttpOnly: true, SameSite: http.SameSiteStrictMode,
		Secure: c.Request.TLS != nil || c.GetHeader("X-Forwarded-Proto") == "https",
	})
}
