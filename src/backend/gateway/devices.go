package gateway

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5"
)

const (
	linkTTL  = 10 * time.Minute
	maxLinks = 1000 // anybody can ask for a link, so the table has a limit

	// an agent token can only send data, it can't read or delete anything
	agentRole = "agent"
)

// How a computer gets connected (FR-31, FR-38): the agent asks for a link and opens it in the
// browser, the user reads the consent text and presses Agree, the agent picks up its device token.

func (g *Gateway) newDeviceLink(c *gin.Context) {
	var in struct {
		OS             string `json:"os" binding:"required,oneof=windows macos"`
		ConsentVersion int    `json:"consent_version" binding:"required,min=1,max=10000"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	if _, err := g.pool.Exec(ctx, `DELETE FROM gateway.device_links WHERE expires_at < now()`); err != nil {
		databaseError(c, err)
		return
	}
	secret, code := rand.Text()+rand.Text(), rand.Text()
	hash := sha256.Sum256([]byte(secret))
	tag, err := g.pool.Exec(ctx, `INSERT INTO gateway.device_links (secret_hash, code, os, consent_version, expires_at)
		SELECT $1, $2, $3, $4, $5 WHERE (SELECT count(*) FROM gateway.device_links) < $6`,
		hash[:], code, in.OS, in.ConsentVersion, time.Now().Add(linkTTL), maxLinks)
	if err != nil {
		databaseError(c, err)
		return
	}
	if tag.RowsAffected() == 0 {
		fail(c, http.StatusTooManyRequests, "too_many_links")
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, gin.H{
		"secret":     secret,
		"url":        g.cfg.CORSOrigins[0] + "/connect?code=" + code,
		"expires_in": int(linkTTL.Seconds()),
	})
}

// approveDevice is the button Agree. It also turns collecting back on if it was stopped.
func (g *Gateway) approveDevice(c *gin.Context) {
	var in struct {
		Code           string `json:"code" binding:"required"`
		ConsentVersion int    `json:"consent_version" binding:"required"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	var version int
	err := g.pool.QueryRow(ctx, `SELECT consent_version FROM gateway.device_links
		WHERE code = $1 AND user_id IS NULL AND expires_at > now()`, in.Code).Scan(&version)
	if errors.Is(err, pgx.ErrNoRows) {
		fail(c, http.StatusNotFound, "link_expired")
		return
	}
	if err != nil {
		databaseError(c, err)
		return
	}
	if version != in.ConsentVersion { // agreed to a text that this agent doesn't know
		fail(c, http.StatusConflict, "other_consent_version")
		return
	}
	tag, err := g.pool.Exec(ctx, `WITH u AS (SELECT id FROM gateway.users WHERE pseudo_user_id = $2),
		link AS (
			UPDATE gateway.device_links SET user_id = u.id FROM u
			WHERE code = $1 AND user_id IS NULL AND expires_at > now()
			RETURNING u.id
		)
		UPDATE gateway.users SET collection_stopped = false FROM link WHERE users.id = link.id`,
		in.Code, caller(c).Subject)
	if err != nil {
		databaseError(c, err)
		return
	}
	if tag.RowsAffected() == 0 {
		fail(c, http.StatusNotFound, "link_expired")
		return
	}
	c.JSON(http.StatusOK, gin.H{"status": "connected"})
}

// pairDevice: the agent asks if the user has agreed. The device token is given out once.
func (g *Gateway) pairDevice(c *gin.Context) {
	var in struct {
		Secret string `json:"secret" binding:"required"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	token := rand.Text() + rand.Text()
	secretHash := sha256.Sum256([]byte(in.Secret))
	tag, err := g.pool.Exec(ctx, `WITH link AS (
			DELETE FROM gateway.device_links
			WHERE secret_hash = $1 AND user_id IS NOT NULL AND expires_at > now()
			RETURNING user_id, os
		)
		INSERT INTO gateway.devices (user_id, token_hash, os) SELECT user_id, $2, os FROM link`,
		secretHash[:], hashDeviceToken(token))
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	if tag.RowsAffected() == 1 {
		c.JSON(http.StatusOK, gin.H{"device_token": token})
		return
	}
	var waiting bool
	if err := g.pool.QueryRow(ctx, `SELECT EXISTS (SELECT FROM gateway.device_links
		WHERE secret_hash = $1 AND expires_at > now())`, secretHash[:]).Scan(&waiting); err != nil {
		databaseError(c, err)
		return
	}
	if !waiting {
		fail(c, http.StatusNotFound, "link_expired")
		return
	}
	c.JSON(http.StatusAccepted, gin.H{"status": "waiting"})
}

func (g *Gateway) deviceToken(c *gin.Context) {
	var in struct {
		Token string `json:"device_token" binding:"required"`
	}
	if !readSmallBody(c, &in) {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	var userID string
	err := g.pool.QueryRow(ctx, `UPDATE gateway.devices d SET last_seen = now() FROM gateway.users u
		WHERE u.id = d.user_id AND token_hash = $1 AND revoked_at IS NULL
		RETURNING pseudo_user_id`, hashDeviceToken(in.Token)).Scan(&userID)
	if errors.Is(err, pgx.ErrNoRows) {
		fail(c, http.StatusUnauthorized, "invalid_credentials")
		return
	}
	if err != nil {
		databaseError(c, err)
		return
	}
	g.sendToken(c, userID, agentRole)
}

func hashDeviceToken(token string) string {
	hash := sha256.Sum256([]byte(token))
	return hex.EncodeToString(hash[:])
}

// peopleOnly keeps agent tokens away from everything a person sees or does in the dashboard.
func peopleOnly(c *gin.Context) {
	if caller(c).Role == agentRole {
		fail(c, http.StatusForbidden, "forbidden")
	}
}
