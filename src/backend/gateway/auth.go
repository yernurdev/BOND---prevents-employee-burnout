package gateway

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/golang-jwt/jwt/v5"
	"github.com/jackc/pgx/v5"
	"golang.org/x/crypto/bcrypt"
)

// claims is what a token holds. Subject is the pseudonymous ID: anybody can read a token,
// so it has no name, e-mail or account ID.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

const claimsKey = "claims"

// noUserHash is compared when the e-mail is unknown. Without it a fast answer would show
// which e-mails have an account. The cost is the same as for real passwords.
var noUserHash, _ = bcrypt.GenerateFromPassword([]byte("no such user"), bcrypt.DefaultCost)

func (g *Gateway) login(c *gin.Context) {
	var in struct {
		Email    string `json:"email" binding:"required,email"`
		Password string `json:"password" binding:"required"`
		Remember bool   `json:"remember"` // the dashboard, the agent does not need it
	}
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 4096)
	if err := c.ShouldBindJSON(&in); err != nil {
		fail(c, http.StatusBadRequest, "invalid_request")
		return
	}

	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	hash := string(noUserHash)
	var userID, role string
	err := g.pool.QueryRow(ctx, `SELECT pseudo_user_id, role, password_hash FROM gateway.users
		WHERE lower(email) = lower($1)`, in.Email).Scan(&userID, &role, &hash)
	if err != nil && !errors.Is(err, pgx.ErrNoRows) {
		databaseError(c, err)
		return
	}
	// userID is empty when there is no such user.
	if bcrypt.CompareHashAndPassword([]byte(hash), []byte(in.Password)) != nil || userID == "" {
		fail(c, http.StatusUnauthorized, "invalid_credentials")
		return
	}

	if in.Remember {
		if err := g.startSession(ctx, c, userID); err != nil {
			databaseError(c, err)
			return
		}
	}
	g.sendToken(c, userID, role)
}

func (g *Gateway) sendToken(c *gin.Context, userID, role string) {
	token, err := g.newToken(userID, role, time.Now())
	if err != nil {
		slog.Error("sign token", "err", err)
		fail(c, http.StatusInternalServerError, "internal")
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, gin.H{
		"access_token": token,
		"token_type":   "Bearer",
		"expires_in":   int(g.cfg.AccessTTL.Seconds()),
	})
}

func (g *Gateway) newToken(userID, role string, now time.Time) (string, error) {
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims{role, jwt.RegisteredClaims{
		Subject:   userID,
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(g.cfg.AccessTTL)),
	}}).SignedString([]byte(g.cfg.JWTSecret))
}

// authenticate stops a request without a valid token. Handlers after it can call caller.
func (g *Gateway) authenticate(c *gin.Context) {
	scheme, token, _ := strings.Cut(c.GetHeader("Authorization"), " ")
	var cl claims
	_, err := jwt.ParseWithClaims(token, &cl,
		func(*jwt.Token) (any, error) { return []byte(g.cfg.JWTSecret), nil },
		jwt.WithValidMethods([]string{jwt.SigningMethodHS256.Alg()}), jwt.WithExpirationRequired())
	if err != nil || !strings.EqualFold(scheme, "Bearer") {
		c.Header("WWW-Authenticate", "Bearer")
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	c.Set(claimsKey, cl)
}

// caller returns who sent the request: Subject is the pseudonymous ID, Role is the role.
func caller(c *gin.Context) claims {
	return c.MustGet(claimsKey).(claims)
}

// me returns the caller's own account. user_id is the value the agent puts in a batch.
func (g *Gateway) me(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	userID := caller(c).Subject
	var email, role string
	err := g.pool.QueryRow(ctx, `SELECT email, role FROM gateway.users WHERE pseudo_user_id = $1`,
		userID).Scan(&email, &role)
	if errors.Is(err, pgx.ErrNoRows) { // the account was deleted after the login
		fail(c, http.StatusUnauthorized, "unauthorized")
		return
	}
	if err != nil {
		databaseError(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"user_id": userID, "email": email, "role": role})
}

func databaseError(c *gin.Context, err error) {
	slog.Error("database", "route", c.FullPath(), "err", err)
	fail(c, http.StatusServiceUnavailable, "database_unavailable")
}
