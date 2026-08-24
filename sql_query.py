import streamlit as st
from database import get_connection
import pandas as pd


def run_query(query):
    conn = get_connection()

    try:
        df = pd.read_sql(query, conn)
        return df

    finally:
        conn.close()


def sql_query_page():

    st.title("🗄️ SQL Query Analysis")

    query_option = st.selectbox(
        "Select a SQL Query",
        [
            "1. Team with the most wins",
            "2. Team with the most goals",
            "3. Top 5 players by points",
            "4. Players with more than 20 goals",
            "5. Teams above average league points",
            "6. Divisions with average points above 90",
            "7. Players with most penalty minutes",
            "8. Teams with most home wins",
            "9. Teams with most away wins",
            "10. Top 10 players by goals"
        ]
    )

    if query_option == "1. Team with the most wins":

        query = """
        SELECT
            t.team_name,
            s.wins,
            s.losses,
            s.ot_losses,
            s.points
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        ORDER BY s.wins DESC
        LIMIT 1;
        """

    elif query_option == "2. Team with the most goals":

        query = """
        SELECT
            t.team_name,
            s.goals_for
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        ORDER BY s.goals_for DESC
        LIMIT 1;
        """

    elif query_option == "3. Top 5 players by points":

        query = """
        SELECT
            p.first_name,
            p.last_name,
            t.team_name,
            SUM(gs.points) AS total_points
        FROM game_stats gs
        JOIN players p
            ON gs.player_id = p.player_id
        JOIN teams t
            ON gs.team_id = t.team_id
        GROUP BY
            p.player_id,
            p.first_name,
            p.last_name,
            t.team_name
        ORDER BY total_points DESC
        LIMIT 5;
        """

    elif query_option == "4. Players with more than 20 goals":

        query = """
        SELECT
            p.first_name,
            p.last_name,
            t.team_name,
            SUM(gs.goals) AS total_goals,
            SUM(gs.assists) AS total_assists,
            SUM(gs.points) AS total_points
        FROM game_stats gs
        JOIN players p
            ON gs.player_id = p.player_id
        JOIN teams t
            ON gs.team_id = t.team_id
        GROUP BY
            p.player_id,
            p.first_name,
            p.last_name,
            t.team_name
        HAVING SUM(gs.goals) > 20
        ORDER BY total_goals DESC;
        """

    elif query_option == "5. Teams above average league points":

        query = """
        SELECT
            t.team_name,
            s.points
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        WHERE s.points > (
            SELECT AVG(points)
            FROM standings
        )
        ORDER BY s.points DESC;
        """

    elif query_option == "6. Divisions with average points above 90":

        query = """
        SELECT
            t.division_name,
            AVG(s.points) AS average_points
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        GROUP BY t.division_name
        HAVING AVG(s.points) > 90
        ORDER BY average_points DESC;
        """

    elif query_option == "7. Players with most penalty minutes":

        query = """
        SELECT
            p.first_name,
            p.last_name,
            t.team_name,
            SUM(gs.penalty_min) AS total_penalty_minutes
        FROM game_stats gs
        JOIN players p
            ON gs.player_id = p.player_id
        JOIN teams t
            ON gs.team_id = t.team_id
        GROUP BY
            p.player_id,
            p.first_name,
            p.last_name,
            t.team_name
        ORDER BY total_penalty_minutes DESC
        LIMIT 10;
        """

    elif query_option == "8. Teams with most home wins":

        query = """
        SELECT
            t.team_name,
            s.home_wins
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        ORDER BY s.home_wins DESC
        LIMIT 10;
        """

    elif query_option == "9. Teams with most away wins":

        query = """
        SELECT
            t.team_name,
            s.away_wins
        FROM standings s
        JOIN teams t
            ON s.team_id = t.team_id
        ORDER BY s.away_wins DESC
        LIMIT 10;
        """

    else:

        query = """
        SELECT
            p.first_name,
            p.last_name,
            t.team_name,
            SUM(gs.goals) AS total_goals
        FROM game_stats gs
        JOIN players p
            ON gs.player_id = p.player_id
        JOIN teams t
            ON gs.team_id = t.team_id
        GROUP BY
            p.player_id,
            p.first_name,
            p.last_name,
            t.team_name
        ORDER BY total_goals DESC
        LIMIT 10;
        """

    try:

        df = run_query(query)

        if df.empty:
            st.warning("No data found.")

        else:
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(f"SQL Error: {e}")