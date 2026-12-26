package gateway

import (
	"context"
	"net/http"
	"slices"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5"

	"github.com/yernurdev/bond/src/backend/telemetry"
)

func (g *Gateway) requireRole(roles ...string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if !slices.Contains(roles, caller(c).Role) {
			fail(c, http.StatusForbidden, "forbidden")
		}
	}
}

// teamTrend shows a manager their team and HR the whole organisation (FR-21, FR-24).
func (g *Gateway) teamTrend(c *gin.Context) {
	to, days, ok := trendParams(c)
	if !ok {
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), 5*time.Second)
	defer cancel()
	name, members, err := g.group(ctx, caller(c))
	if err != nil {
		databaseError(c, err)
		return
	}
	list, err := g.telemetry.GroupTrend(ctx, members, to, days)
	if err != nil {
		databaseError(c, err)
		return
	}
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, gin.H{"name": name, "members": len(members), "min_people": telemetry.MinGroup, "days": list})
}

func (g *Gateway) group(ctx context.Context, cl claims) (string, []string, error) {
	// only employees: with their own data inside, a manager could work out the other four
	name := "All teams"
	query := `SELECT pseudo_user_id FROM gateway.users WHERE role = 'employee' AND $1 <> ''`
	if cl.Role != "hr_admin" {
		query = `SELECT u.pseudo_user_id FROM gateway.users u JOIN gateway.users m USING (team_id)
			WHERE m.pseudo_user_id = $1 AND u.role = 'employee'`
		err := g.pool.QueryRow(ctx, `SELECT coalesce((SELECT t.name FROM gateway.teams t
			JOIN gateway.users u ON u.team_id = t.id WHERE u.pseudo_user_id = $1), 'No team')`, cl.Subject).Scan(&name)
		if err != nil {
			return "", nil, err
		}
	}
	rows, err := g.pool.Query(ctx, query, cl.Subject)
	if err != nil {
		return "", nil, err
	}
	members, err := pgx.CollectRows(rows, pgx.RowTo[string])
	return name, members, err
}

func (g *Gateway) deleteData(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 20*time.Second)
	defer cancel()
	if err := g.telemetry.DeleteUser(ctx, caller(c).Subject); err != nil {
		databaseError(c, err)
		return
	}
	c.Status(http.StatusNoContent)
}
