import streamlit as st
import pymysql
import pandas as pd
from streamlit_option_menu import option_menu
from database import get_connection


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="NHL Analytics Hub",
    page_icon="🏒",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #252631;
    }

    /* Sidebar title */
    [data-testid="stSidebar"] h2 {
        color: white !important;
    }

    /* Option menu normal text */
    .nav-link {
        color: #333333 !important;
        font-weight: 500 !important;
    }

    /* Option menu icons */
    .nav-link .icon {
        color: #555555 !important;
    }

    /* Selected menu */
    .nav-link-selected {
        background-color: #ff4b4b !important;
        color: white !important;
        font-weight: bold !important;
    }

    .nav-link-selected .icon {
        color: white !important;
    }

    /* Main title */
    .main-title {
        font-size: 45px;
        font-weight: bold;
        color: white;
    }

    /* Subtitle */
    .subtitle {
        font-size: 20px;
        color: #dddddd;
    }

</style>
""", unsafe_allow_html=True)


# ============================================================
# DATABASE HELPER
# ============================================================

def get_one(query, params=None):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(query, params)

        result = cursor.fetchone()

        cursor.close()

        return result

    finally:

        conn.close()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <h2 style="color:white;">
            🏒 NHL Analytics Hub
        </h2>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    selected = option_menu(

        menu_title=None,

        options=[
            "Home",
            "Standings",
            "Team Info",
            "Player Search",
            "Game Results",
            "Leaderboards",
            "SQL Query"
        ],

        icons=[
            "house",
            "list-ol",
            "people",
            "search",
            "controller",
            "bar-chart",
            "code-slash"
        ],

        default_index=0,

        styles={

            "container": {
                "padding": "0!important",
                "background-color": "#ffffff"
            },

            "icon": {
                "color": "#555555",
                "font-size": "18px"
            },

            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "5px",
                "color": "#333333"
            },

            "nav-link-selected": {
                "background-color": "#ff4b4b",
                "color": "white",
                "font-weight": "bold"
            }
        }
    )


# ============================================================
# HOME PAGE
# ============================================================

if selected == "Home":

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    st.markdown(
        '<div class="main-title">🏒 NHL Analytics Hub</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Explore Teams, Players, Standings & Game Statistics'
        '</div>',
        unsafe_allow_html=True
    )

    st.write(
        "API-driven hockey data pipeline with SQL analysis and Streamlit dashboard"
    )

    st.divider()

    # ========================================================
    # KPI SECTION
    # ========================================================

    try:

        # TOTAL TEAMS
        result = get_one(
            "SELECT COUNT(*) AS total_teams FROM teams"
        )
        total_teams = result["total_teams"]


        # TOTAL PLAYERS
        result = get_one(
            "SELECT COUNT(*) AS total_players FROM players"
        )
        total_players = result["total_players"]


        # TOTAL GAMES
        result = get_one(
            "SELECT COUNT(*) AS total_games FROM games"
        )
        total_games = result["total_games"]


        # TOTAL GOALS
        result = get_one(
            """
            SELECT COALESCE(SUM(goals_for), 0) AS total_goals
            FROM standings
            """
        )
        total_goals = result["total_goals"]


        # ====================================================
        # DISPLAY KPI CARDS
        # ====================================================

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "🏒 Total Teams",
                total_teams
            )

        with col2:
            st.metric(
                "👤 Total Players",
                total_players
            )

        with col3:
            st.metric(
                "🎮 Total Games",
                total_games
            )

        with col4:
            st.metric(
                "🥅 Total Goals",
                total_goals
            )

    except Exception as e:

        st.error(
            f"Error loading KPI data: {e}"
        )


    st.divider()


    # ========================================================
    # HIGHLIGHTS
    # ========================================================

    col1, col2, col3 = st.columns(3)


    # ========================================================
    # TOP SCORER
    # ========================================================

    with col1:

        st.subheader("⭐ Top Scorer")

        try:

            result = get_one(
                """
                SELECT
                    p.first_name,
                    p.last_name,
                    SUM(gs.points) AS total_points

                FROM game_stats gs

                INNER JOIN players p
                    ON gs.player_id = p.player_id

                GROUP BY
                    p.player_id,
                    p.first_name,
                    p.last_name

                ORDER BY
                    total_points DESC

                LIMIT 1
                """
            )

            if result:

                first_name = result["first_name"]
                last_name = result["last_name"]
                points = result["total_points"]

                st.metric(
                    "Top Scorer",
                    f"{first_name} {last_name}",
                    f"{points} points"
                )

            else:

                st.info(
                    "No player statistics found."
                )

        except Exception as e:

            st.error(
                f"Top Scorer error: {e}"
            )


    # ========================================================
    # BEST SAVE %
    # ========================================================

    with col2:

        st.subheader("🥅 Best Save %")

        st.metric(
            "Best Goalie",
            "N/A",
            "Goalie statistics not available"
        )


    # ========================================================
    # LEAGUE LEADER
    # ========================================================

    with col3:

        st.subheader("🏆 League Leader")

        try:

            result = get_one(
                """
                SELECT
                    t.team_name,
                    s.points

                FROM standings s

                INNER JOIN teams t
                    ON s.team_id = t.team_id

                ORDER BY
                    s.points DESC

                LIMIT 1
                """
            )

            if result:

                team_name = result["team_name"]
                points = result["points"]

                st.metric(
                    "League Leader",
                    team_name,
                    f"{points} points"
                )

            else:

                st.info(
                    "No standings data found."
                )

        except Exception as e:

            st.error(
                f"League Leader error: {e}"
            )


    st.divider()


    # ========================================================
    # DESCRIPTION
    # ========================================================

    st.subheader("📊 Explore NHL Data")

    st.write(
        """
        Use the navigation menu to explore:

        **📋 Standings**  
        View team standings, wins, losses and points.

        **👥 Team Info**  
        View NHL teams and their players.

        **🔎 Player Search**  
        Search for individual players.

        **🎮 Game Results**  
        View game schedules and scores.

        **📈 Leaderboards**  
        View top players and teams.

        **🗄️ SQL Query**  
        Run the 10 required SQL analysis queries.
        """
    )



elif selected == "Standings":

    st.title("🏒 NHL Standings")
    st.write("View NHL team standings")

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Get all standings
        query = """
        SELECT *
        FROM standings
        ORDER BY points DESC
        """

        cursor.execute(query)

        rows = cursor.fetchall()

        columns = [column[0] for column in cursor.description]

        if rows:

            df = pd.DataFrame(rows, columns=columns)

            # Get team information
            team_query = """
            SELECT
                team_id,
                team_name,
                team_abbrev,
                conference_name,
                division_name
            FROM teams
            """

            cursor.execute(team_query)

            team_rows = cursor.fetchall()

            team_columns = [
                column[0]
                for column in cursor.description
            ]

            team_df = pd.DataFrame(
                team_rows,
                columns=team_columns
            )

            # Join standings with teams
            df = df.merge(
                team_df,
                on="team_id",
                how="left"
            )

            # -----------------------------------------
            # FILTERS
            # -----------------------------------------

            col1, col2 = st.columns(2)

            with col1:

                conferences = [
                    "All"
                ] + sorted(
                    df["conference_name"]
                    .dropna()
                    .unique()
                    .tolist()
                )

                selected_conference = st.selectbox(
                    "Conference",
                    conferences
                )

            with col2:

                divisions = [
                    "All"
                ] + sorted(
                    df["division_name"]
                    .dropna()
                    .unique()
                    .tolist()
                )

                selected_division = st.selectbox(
                    "Division",
                    divisions
                )

            # -----------------------------------------
            # APPLY FILTERS
            # -----------------------------------------

            if selected_conference != "All":

                df = df[
                    df["conference_name"]
                    == selected_conference
                ]

            if selected_division != "All":

                df = df[
                    df["division_name"]
                    == selected_division
                ]

            # -----------------------------------------
            # DISPLAY COLUMNS
            # -----------------------------------------

            display_columns = [
                "team_name",
                "team_abbrev",
                "conference_name",
                "division_name",
                "games_played",
                "wins",
                "losses",
                "ot_losses",
                "points",
                "goals_for",
                "goals_against",
                "home_wins",
                "away_wins",
                "streak_type",
                "streak_count"
            ]

            # Only display columns that actually exist
            display_columns = [
                col
                for col in display_columns
                if col in df.columns
            ]

            st.dataframe(
                df[display_columns],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No standings data found."
            )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Error loading standings: {e}"
        )

elif selected == "Team Info":        

    st.title("🏒 Team Information")
    st.write("Select a team to view its details and roster.")

    try:

        conn = get_connection()
        cursor = conn.cursor()

        # ==========================================
        # GET ALL TEAMS
        # ==========================================

        team_query = """
        SELECT
            team_id,
            team_name,
            team_abbrev,
            conference_name,
            division_name,
            logo_url
        FROM teams
        ORDER BY team_name
        """

        cursor.execute(team_query)

        team_rows = cursor.fetchall()

        team_columns = [
            column[0]
            for column in cursor.description
        ]

        teams_df = pd.DataFrame(
            team_rows,
            columns=team_columns
        )

        if teams_df.empty:

            st.warning("No teams found.")

        else:

            # ==========================================
            # TEAM SELECTBOX
            # ==========================================

            selected_team = st.selectbox(
                "Select a Team",
                teams_df["team_name"].tolist()
            )

            # Get selected team's information
            team = teams_df[
                teams_df["team_name"] == selected_team
            ].iloc[0]

            team_id = int(team["team_id"])

            # ==========================================
            # TEAM HEADER
            # ==========================================

            st.divider()

            col1, col2 = st.columns([1, 3])

            with col1:

                if pd.notna(team["logo_url"]):

                    st.image(
                        team["logo_url"],
                        width=150
                    )

                else:

                    st.markdown(
                        "## 🏒"
                    )

            with col2:

                st.header(
                    team["team_name"]
                )

                st.write(
                    f"**Abbreviation:** {team['team_abbrev']}"
                )

                st.write(
                    f"**Conference:** {team['conference_name']}"
                )

                st.write(
                    f"**Division:** {team['division_name']}"
                )

            st.divider()

            # ==========================================
            # GET TEAM PLAYERS
            # ==========================================

            player_query = """
            SELECT
                player_id,
                first_name,
                last_name,
                position,
                jersey_number,
                birth_date,
                birth_country,
                height_cm,
                weight_kg,
                shoots_catches,
                headshot_url
            FROM players
            WHERE team_id = %s
            ORDER BY
                position,
                jersey_number
            """

            cursor.execute(
                player_query,
                (team_id,)
            )

            player_rows = cursor.fetchall()

            player_columns = [
                column[0]
                for column in cursor.description
            ]

            players_df = pd.DataFrame(
                player_rows,
                columns=player_columns
            )

            # ==========================================
            # ROSTER
            # ==========================================

            st.subheader(
                f"👥 {selected_team} Roster"
            )

            if players_df.empty:

                st.warning(
                    "No players found for this team."
                )

            else:

                # --------------------------------------
                # FORWARDS
                # --------------------------------------

                forwards = players_df[
                    players_df["position"].isin(
                        ["C", "LW", "RW"]
                    )
                ]

                if not forwards.empty:

                    st.subheader("🏒 Forwards")

                    st.dataframe(
                        forwards[
                            [
                                "jersey_number",
                                "first_name",
                                "last_name",
                                "position",
                                "birth_date",
                                "birth_country",
                                "shoots_catches"
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                # --------------------------------------
                # DEFENSEMEN
                # --------------------------------------

                defensemen = players_df[
                    players_df["position"] == "D"
                ]

                if not defensemen.empty:

                    st.subheader("🛡️ Defensemen")

                    st.dataframe(
                        defensemen[
                            [
                                "jersey_number",
                                "first_name",
                                "last_name",
                                "position",
                                "birth_date",
                                "birth_country",
                                "shoots_catches"
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                # --------------------------------------
                # GOALIES
                # --------------------------------------

                goalies = players_df[
                    players_df["position"] == "G"
                ]

                if not goalies.empty:

                    st.subheader("🥅 Goalies")

                    st.dataframe(
                        goalies[
                            [
                                "jersey_number",
                                "first_name",
                                "last_name",
                                "position",
                                "birth_date",
                                "birth_country",
                                "shoots_catches"
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Error loading team information: {e}"
        )

elif selected == "Player Search":

    st.title("🔎 Player Search")
    st.write("Search for an NHL player and view their information.")

    try:

        conn = get_connection()
        cursor = conn.cursor()

        # ==========================================
        # PLAYER SEARCH BOX
        # ==========================================

        search_name = st.text_input(
            "Enter player name",
            placeholder="Example: Connor McDavid"
        )

        if search_name:

            # ======================================
            # SEARCH PLAYER
            # ======================================

            player_query = """
            SELECT
                p.player_id,
                p.first_name,
                p.last_name,
                p.position,
                p.jersey_number,
                p.birth_date,
                p.birth_country,
                p.height_cm,
                p.weight_kg,
                p.shoots_catches,
                p.headshot_url,
                t.team_name,
                t.team_abbrev
            FROM players p
            LEFT JOIN teams t
                ON p.team_id = t.team_id
            WHERE CONCAT(p.first_name, ' ', p.last_name)
                  LIKE %s
            ORDER BY p.last_name, p.first_name
            """

            search_value = "%" + search_name + "%"

            cursor.execute(
                player_query,
                (search_value,)
            )

            players = cursor.fetchall()

            if players:

                # ==================================
                # DISPLAY SEARCH RESULTS
                # ==================================

                for player in players:

                    st.divider()

                    col1, col2 = st.columns(
                        [1, 3]
                    )

                    with col1:

                        if player["headshot_url"]:

                            st.image(
                                player["headshot_url"],
                                width=150
                            )

                        else:

                            st.markdown(
                                "### 🏒"
                            )

                    with col2:

                        st.header(
                            f"{player['first_name']} "
                            f"{player['last_name']}"
                        )

                        st.write(
                            f"**Team:** "
                            f"{player['team_name']}"
                        )

                        st.write(
                            f"**Position:** "
                            f"{player['position']}"
                        )

                        st.write(
                            f"**Jersey:** "
                            f"#{player['jersey_number']}"
                        )

                        st.write(
                            f"**Birth Country:** "
                            f"{player['birth_country']}"
                        )

                    # ==================================
                    # PLAYER DETAILS
                    # ==================================

                    st.subheader("Player Details")

                    c1, c2, c3, c4 = st.columns(4)

                    with c1:

                        st.metric(
                            "Height",
                            f"{player['height_cm']} cm"
                        )

                    with c2:

                        st.metric(
                            "Weight",
                            f"{player['weight_kg']} kg"
                        )

                    with c3:

                        st.metric(
                            "Shoots/Catches",
                            player["shoots_catches"]
                        )

                    with c4:

                        st.metric(
                            "Position",
                            player["position"]
                        )

                    # ==================================
                    # SEASON STATISTICS
                    # ==================================

                    stats_query = """
                SELECT *
                FROM game_stats
                WHERE player_id = %s
                ORDER BY season DESC
                """

                    cursor.execute(
                        stats_query,
                        (player["player_id"],)
                    )

                    stats = cursor.fetchall()

                    st.subheader("📊 Game Statistics")
                    

                    if stats:

                        stats_columns = [
                            column[0]
                            for column in cursor.description
                        ]

                        stats_df = pd.DataFrame(
                            stats,
                            columns=stats_columns
                        )

                        st.dataframe(
                            stats_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.info(
                            "No game statistics found."
                        )

            else:

                st.warning(
                    "No player found. "
                    "Try another name."
                )

        else:

            st.info(
                "Enter a player name above to search."
            )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Error searching for player: {e}"
        )


elif selected == "Game Results":

    st.title("🏒 Game Results")
    st.write("View and filter NHL games.")

    try:

        conn = get_connection()
        cursor = conn.cursor()

        # Get teams
        cursor.execute("""
            SELECT team_id, team_name
            FROM teams
            ORDER BY team_name
        """)

        teams = cursor.fetchall()

        team_names = ["All Teams"]

        for team in teams:
            team_names.append(team["team_name"])

        # -----------------------------
        # FILTERS
        # -----------------------------

        col1, col2 = st.columns(2)

        with col1:
            selected_team = st.selectbox(
                "Select Team",
                team_names
            )

        with col2:
            selected_state = st.selectbox(
                "Game State",
                ["All", "OFF", "FUT", "LIVE"]
            )

        use_date = st.checkbox(
            "Filter by date"
        )

        selected_date = None

        if use_date:

            selected_date = st.date_input(
                "Select Game Date"
            )

        # -----------------------------
        # SQL QUERY
        # -----------------------------

        query = """
            SELECT
                g.game_id,
                g.game_date,
                ht.team_name AS home_team,
                at.team_name AS away_team,
                g.home_score,
                g.away_score,
                g.game_state,
                g.venue_name

            FROM games g

            JOIN teams ht
                ON g.home_team_id = ht.team_id

            JOIN teams at
                ON g.away_team_id = at.team_id

            WHERE 1=1
        """

        params = []

        # Team filter
        if selected_team != "All Teams":

            query += """
                AND (
                    ht.team_name = %s
                    OR at.team_name = %s
                )
            """

            params.append(selected_team)
            params.append(selected_team)

        # Game state filter
        if selected_state != "All":

            query += """
                AND g.game_state = %s
            """

            params.append(selected_state)

        # Date filter
        if selected_date is not None:

            query += """
                AND g.game_date = %s
            """

            params.append(selected_date)

        # Sort newest first
        query += """
            ORDER BY g.game_date DESC
        """

        # Execute
        cursor.execute(
            query,
            tuple(params)
        )

        results = cursor.fetchall()

        # -----------------------------
        # DISPLAY
        # -----------------------------

        if results:

            df = pd.DataFrame(results)

            st.success(
                f"{len(df)} game(s) found."
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No games found for the selected filters."
            )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Error loading games: {e}"
        )

elif selected == "Leaderboards":

    st.title("🏆 NHL Leaderboards")
    st.write("Top player performances based on game statistics.")

    try:

        conn = get_connection()
        cursor = conn.cursor()

        # ==========================================
        # SELECT LEADERBOARD
        # ==========================================

        leaderboard = st.selectbox(
            "Choose Leaderboard",
            [
                "Top Point Scorers",
                "Most Goals",
                "Most Assists",
                "Most Shots",
                "Most Penalty Minutes"
            ]
        )

        # ==========================================
        # TOP POINT SCORERS
        # ==========================================

        if leaderboard == "Top Point Scorers":

            query = """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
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

                LIMIT 10
            """

        # ==========================================
        # MOST GOALS
        # ==========================================

        elif leaderboard == "Most Goals":

            query = """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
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

                LIMIT 10
            """

        # ==========================================
        # MOST ASSISTS
        # ==========================================

        elif leaderboard == "Most Assists":

            query = """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.assists) AS total_assists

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

                ORDER BY total_assists DESC

                LIMIT 10
            """

        # ==========================================
        # MOST SHOTS
        # ==========================================

        elif leaderboard == "Most Shots":

            query = """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.shots) AS total_shots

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

                ORDER BY total_shots DESC

                LIMIT 10
            """

        # ==========================================
        # MOST PENALTY MINUTES
        # ==========================================

        else:

            query = """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.penalty_min) AS penalty_minutes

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

                ORDER BY penalty_minutes DESC

                LIMIT 10
            """

        # ==========================================
        # RUN QUERY
        # ==========================================

        cursor.execute(query)

        results = cursor.fetchall()

        if results:

            df = pd.DataFrame(results)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No leaderboard data found."
            )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Error loading leaderboard: {e}"
        )

elif selected == "SQL Query":

    st.title("🗄️ SQL Query Analysis")
    st.write("Choose a business question and run the SQL query.")

    try:

        conn = get_connection()
        cursor = conn.cursor()

        # ==========================================
        # 10 SQL QUESTIONS
        # ==========================================

        questions = {

            "1. Which team has scored the most total goals?": """
                SELECT
                    t.team_name,
                    SUM(
                        CASE
                            WHEN g.home_team_id = t.team_id
                            THEN g.home_score
                            ELSE g.away_score
                        END
                    ) AS total_goals
                FROM teams t
                JOIN games g
                    ON t.team_id = g.home_team_id
                    OR t.team_id = g.away_team_id
                GROUP BY t.team_id, t.team_name
                ORDER BY total_goals DESC
                LIMIT 1;
            """,

            "2. Who are the top 5 point scorers?": """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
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
            """,

            "3. Which players have scored more than 20 goals?": """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.goals) AS total_goals,
                    SUM(gs.assists) AS total_assists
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
                HAVING
                    total_goals > 20
                    AND total_assists > 30
                ORDER BY total_goals DESC;
            """,

            "4. Which teams have more wins than the average team?": """
                SELECT
                    team_name,
                    wins
                FROM (
                    SELECT
                        t.team_name,
                        SUM(
                            CASE
                                WHEN
                                    (g.home_team_id = t.team_id
                                     AND g.home_score > g.away_score)
                                    OR
                                    (g.away_team_id = t.team_id
                                     AND g.away_score > g.home_score)
                                THEN 1
                                ELSE 0
                            END
                        ) AS wins
                    FROM teams t
                    JOIN games g
                        ON t.team_id = g.home_team_id
                        OR t.team_id = g.away_team_id
                    GROUP BY t.team_id, t.team_name
                ) AS team_wins
                WHERE wins > (
                    SELECT AVG(wins)
                    FROM (
                        SELECT
                            SUM(
                                CASE
                                    WHEN
                                        (g.home_team_id = t.team_id
                                         AND g.home_score > g.away_score)
                                        OR
                                        (g.away_team_id = t.team_id
                                         AND g.away_score > g.home_score)
                                    THEN 1
                                    ELSE 0
                                END
                            ) AS wins
                        FROM teams t
                        JOIN games g
                            ON t.team_id = g.home_team_id
                            OR t.team_id = g.away_team_id
                        GROUP BY t.team_id
                    ) AS averages
                )
                ORDER BY wins DESC;
            """,

            "5. Which teams have scored more than 100 goals?": """
                SELECT
                    t.team_name,
                    SUM(
                        CASE
                            WHEN g.home_team_id = t.team_id
                            THEN g.home_score
                            ELSE g.away_score
                        END
                    ) AS total_goals
                FROM teams t
                JOIN games g
                    ON t.team_id = g.home_team_id
                    OR t.team_id = g.away_team_id
                GROUP BY t.team_id, t.team_name
                HAVING total_goals > 100
                ORDER BY total_goals DESC;
            """,

            "6. What are the top 10 players by goals?": """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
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
            """,

            "7. What are the top 10 players by assists?": """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.assists) AS total_assists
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
                ORDER BY total_assists DESC
                LIMIT 10;
            """,

            "8. Which teams have the most wins?": """
                SELECT
                    t.team_name,
                    SUM(
                        CASE
                            WHEN
                                (g.home_team_id = t.team_id
                                 AND g.home_score > g.away_score)
                                OR
                                (g.away_team_id = t.team_id
                                 AND g.away_score > g.home_score)
                            THEN 1
                            ELSE 0
                        END
                    ) AS wins
                FROM teams t
                JOIN games g
                    ON t.team_id = g.home_team_id
                    OR t.team_id = g.away_team_id
                GROUP BY t.team_id, t.team_name
                ORDER BY wins DESC;
            """,

            "9. Which players have the most penalty minutes?": """
                SELECT
                    CONCAT(p.first_name, ' ', p.last_name)
                    AS player_name,
                    t.team_name,
                    SUM(gs.penalty_min) AS penalty_minutes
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
                ORDER BY penalty_minutes DESC
                LIMIT 10;
            """,

            "10. Which teams have more than 5 players with game statistics?": """
                SELECT
                    t.team_name,
                    COUNT(DISTINCT gs.player_id) AS player_count
                FROM teams t
                JOIN game_stats gs
                    ON t.team_id = gs.team_id
                GROUP BY t.team_id, t.team_name
                HAVING player_count > 5
                ORDER BY player_count DESC;
            """
        }

        # ==========================================
        # SELECT QUERY
        # ==========================================

        selected_question = st.selectbox(
            "Select a SQL question:",
            list(questions.keys())
        )

        # ==========================================
        # SHOW SQL
        # ==========================================

        with st.expander("View SQL Query"):

            st.code(
                questions[selected_question],
                language="sql"
            )

        # ==========================================
        # RUN BUTTON
        # ==========================================

        if st.button("▶ Run Query"):

            try:

                cursor.execute(
                    questions[selected_question]
                )

                results = cursor.fetchall()

                if results:

                    df = pd.DataFrame(results)

                    st.success(
                        f"{len(df)} result(s) found."
                    )

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        "The query returned no results."
                    )

            except Exception as e:

                st.error(
                    f"SQL Error: {e}"
                )

        cursor.close()
        conn.close()

    except Exception as e:

        st.error(
            f"Database connection error: {e}"
        )