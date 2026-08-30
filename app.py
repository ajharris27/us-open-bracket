import json
from pathlib import Path

import streamlit as st


DATA_FILES = {
    "Men's singles": "us_open_2026_men.json",
    "Women's singles": "us_open_2026_women.json",
}

RESULTS_FILES = {
    "Men's singles": "results_men.json",
    "Women's singles": "results_women.json",
}

PICKS_FILE = Path("picks.json")

PLAYERS = ["Anthony", "Tom"]

ROUND_NAMES = [
    "Round 1",
    "Round 2",
    "Round 3",
    "Round 4",
    "Quarterfinals",
    "Semifinals",
    "Final",
]

POINTS_BY_ROUND = {
    "Round 1": 1,
    "Round 2": 2,
    "Round 3": 4,
    "Round 4": 8,
    "Quarterfinals": 16,
    "Semifinals": 32,
    "Final": 64,
}


# These seed labels are display-only.
# Do not add "(1)" etc. directly into the JSON draw files or results files.
# Keeping seeds here preserves the existing picks.json/results JSON name matching.

MEN_SEEDS = {
    "ZVEREV, Alexander GER": 1,
    "ALCARAZ, Carlos ESP": 2,
    "AUGER-ALIASSIME, Felix CAN": 3,
    "DJOKOVIC, Novak SRB": 4,
    "COBOLLI, Flavio ITA": 5,
    "DE MINAUR, Alex AUS": 6,
    "MEDVEDEV, Daniil": 7,
    "SHELTON, Ben USA": 8,
    "FRITZ, Taylor USA": 9,
    "TSITSIPAS, Stefanos GRE": 10,
    "TIAFOE, Frances USA": 11,
    "MUSETTI, Lorenzo ITA": 12,
    "FERY, Arthur GBR": 13,
    "TIEN, Learner USA": 14,
    "FILS, Arthur FRA": 15,
    "NAKASHIMA, Brandon USA": 16,
    "MENSIK, Jakub CZE": 17,
    "NORRIE, Cameron GBR": 18,
    "CERUNDOLO, Juan Manuel ARG": 19,
    "WONG, Coleman HKG": 20,
    "DARDERI, Luciano ITA": 21,
    "VACHEROT, Valentin MON": 22,
    "CILIC, Marin CRO": 23,
    "MISOLIC, Filip AUT": 24,
    "HANFMANN, Yannick GER": 25,
    "SHIMABUKURO, Sho JPN": 26,
    "RUBLEV, Andrey": 27,
    "CERUNDOLO, Francisco ARG": 28,
    "VAN ASSCHE, Luca FRA": 29,
    "PAUL, Tommy USA": 30,
    "BERGS, Zizou BEL": 31,
    "GIRON, Marcos USA": 32,
}

WOMEN_SEEDS = {
    "SABALENKA, Aryna": 1,
    "RYBAKINA, Elena KAZ": 2,
    "PEGULA, Jessica USA": 3,
    "GAUFF, Coco USA": 4,
    "ANDREEVA, Mirra": 5,
    "NOSKOVA, Linda CZE": 6,
    "MUCHOVA, Karolina CZE": 7,
    "SWIATEK, Iga POL": 8,
    "SVITOLINA, Elina UKR": 9,
    "ANISIMOVA, Amanda USA": 10,
    "KOSTYUK, Marta UKR": 11,
    "BENCIC, Belinda SUI": 12,
    "OSAKA, Naomi JPN": 13,
    "JOVIC, Iva USA": 14,
    "SHNAIDER, Diana": 15,
    "GRABHER, Julia AUT": 16,
    "STOIANA, Mary USA": 17,
    "KESSLER, McCartney USA": 18,
    "PAOLINI, Jasmine ITA": 19,
    "CHWALINSKA, Maja POL": 20,
    "BLINKOVA, Anna": 21,
    "KEYS, Madison USA": 22,
    "QUEVEDO, Kaitlin ESP": 23,
    "POTAPOVA, Anastasia AUT": 24,
    "JACQUEMOT, Elsa FRA": 25,
    "NAVARRO, Emma USA": 26,
    "RAKHIMOVA, Kamilla UZB": 27,
    "BEJLEK, Sara CZE": 28,
    "LI, Ann USA": 29,
    "MARIA, Tatjana GER": 30,
    "ZHANG, Shuai CHN": 31,
    "MERTENS, Elise BEL": 32,
}


def load_draw(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)


def load_results(filename):
    results_path = Path(filename)

    if not results_path.exists():
        return {}

    try:
        with results_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            return data.get("results", {})

        return {}

    except (json.JSONDecodeError, OSError):
        return {}


def load_all_picks():
    if not PICKS_FILE.exists():
        return {}

    try:
        with PICKS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, dict) else {}

    except (json.JSONDecodeError, OSError):
        return {}


def save_all_picks(all_picks):
    with PICKS_FILE.open("w", encoding="utf-8") as file:
        json.dump(all_picks, file, indent=2, ensure_ascii=False)


def seed_lookup_for_draw(draw_name):
    if draw_name == "Men's singles":
        return MEN_SEEDS

    return WOMEN_SEEDS


def display_player_name(player, draw_name):
    if player is None:
        return "Waiting for earlier pick"

    seed_number = seed_lookup_for_draw(draw_name).get(player)

    if seed_number is None:
        return player

    return f"{player} ({seed_number})"


def build_bracket(round_1, saved_picks):
    rounds = []
    current_matches = [
        [player_1, player_2]
        for player_1, player_2 in round_1
    ]

    for round_index, round_name in enumerate(ROUND_NAMES):
        matches = []
        winners = []

        for match_index, (player_1, player_2) in enumerate(current_matches):
            match_id = f"R{round_index + 1}-M{match_index + 1}"

            saved_winner = saved_picks.get(match_id)

            winner = (
                saved_winner
                if saved_winner in (player_1, player_2)
                else None
            )

            matches.append(
                {
                    "id": match_id,
                    "player_1": player_1,
                    "player_2": player_2,
                    "winner": winner,
                }
            )

            winners.append(winner)

        rounds.append(
            {
                "name": round_name,
                "matches": matches,
            }
        )

        if len(current_matches) == 1:
            break

        current_matches = [
            [winners[index], winners[index + 1]]
            for index in range(0, len(winners), 2)
        ]

    return rounds


def picks_from_bracket(bracket):
    return {
        match["id"]: match["winner"]
        for round_data in bracket
        for match in round_data["matches"]
        if match["winner"] is not None
    }


def champion_from_picks(picks):
    return picks.get("R7-M1", "Not picked yet")


def agreement_summary(anthony_picks, tom_picks):
    shared_match_ids = set(anthony_picks).intersection(tom_picks)

    agreements = sum(
        anthony_picks[match_id] == tom_picks[match_id]
        for match_id in shared_match_ids
    )

    differences = len(shared_match_ids) - agreements

    return agreements, differences, len(shared_match_ids)


def get_difference_rows(anthony_picks, tom_picks, bracket):
    round_lookup = {
        match["id"]: round_data["name"]
        for round_data in bracket
        for match in round_data["matches"]
    }

    rows = []

    for match_id in sorted(set(anthony_picks).intersection(tom_picks)):
        if anthony_picks[match_id] != tom_picks[match_id]:
            rows.append(
                {
                    "Round": round_lookup.get(match_id, ""),
                    "Match": match_id,
                    "Anthony": anthony_picks[match_id],
                    "Tom": tom_picks[match_id],
                }
            )

    return rows


def round_name_from_match_id(match_id):
    if match_id.startswith("R1-"):
        return "Round 1"

    if match_id.startswith("R2-"):
        return "Round 2"

    if match_id.startswith("R3-"):
        return "Round 3"

    if match_id.startswith("R4-"):
        return "Round 4"

    if match_id.startswith("QF-"):
        return "Quarterfinals"

    if match_id.startswith("SF-"):
        return "Semifinals"

    if match_id.startswith("F-"):
        return "Final"

    return None


def compute_score_for_player(picks, results, points_by_round):
    round_stats = {
        round_name: {
            "points": 0,
            "correct": 0,
            "incorrect": 0,
        }
        for round_name in ROUND_NAMES
    }

    for match_id, pick in picks.items():
        round_name = round_name_from_match_id(match_id)

        if round_name is None:
            continue

        actual_winner = results.get(match_id)

        if actual_winner is None:
            continue

        if pick == actual_winner:
            round_stats[round_name]["correct"] += 1
            round_stats[round_name]["points"] += points_by_round[round_name]
        else:
            round_stats[round_name]["incorrect"] += 1

    total_points = sum(
        round_stats[round_name]["points"]
        for round_name in ROUND_NAMES
    )

    rounds_list = [
        {
            "round_name": round_name,
            "points": round_stats[round_name]["points"],
            "correct": round_stats[round_name]["correct"],
            "incorrect": round_stats[round_name]["incorrect"],
        }
        for round_name in ROUND_NAMES
    ]

    return {
        "total_points": total_points,
        "rounds": rounds_list,
    }


def player_card_html(player, winner, draw_name):
    if player is None:
        return (
            "<div class='player empty-player'>"
            "<span class='player-name'>Waiting for earlier pick</span>"
            "</div>"
        )

    classes = "player"

    if player == winner:
        classes += " selected-player"

    tick = "✓" if player == winner else ""
    player_display_name = display_player_name(player, draw_name)

    return (
        f"<div class='{classes}'>"
        f"<span class='player-name'>{player_display_name}</span>"
        f"<strong class='winner-tick'>{tick}</strong>"
        "</div>"
    )


def match_card_html(match, draw_name):
    return (
        "<div class='bracket-match'>"
        f"<div class='match-label'>{match['id']}</div>"
        f"{player_card_html(match['player_1'], match['winner'], draw_name)}"
        f"{player_card_html(match['player_2'], match['winner'], draw_name)}"
        "</div>"
    )


def render_true_draw_html(bracket, draw_name):
    """
    Create a wide, horizontal tournament draw.

    Round 1 cards are spaced at 104px apart. That leaves enough room
    for the match label and both player rows without the next card
    overlapping the one above it.
    """
    match_height = 104
    html_parts = []

    html_parts.append("<div class='true-draw-wrapper'>")
    html_parts.append("<div class='draw-canvas'>")

    for round_index, round_data in enumerate(bracket):
        round_name = round_data["name"]
        matches = round_data["matches"]

        spacing = match_height * (2 ** round_index)

        html_parts.append("<div class='draw-round'>")
        html_parts.append(f"<div class='round-heading'>{round_name}</div>")
        html_parts.append("<div class='round-column'>")

        for match_index, match in enumerate(matches):
            if round_index == 0:
                top = match_index * match_height
            else:
                top = (
                    match_index * spacing
                    + (spacing / 2)
                    - (match_height / 2)
                )

            html_parts.append(
                f"<div class='match-slot' style='top:{top}px;'>"
                f"{match_card_html(match, draw_name)}"
                "</div>"
            )

        html_parts.append("</div>")
        html_parts.append("</div>")

    html_parts.append("</div>")
    html_parts.append("</div>")

    return "\n".join(html_parts)


def render_picker_round(round_data, player_name, draw_name):
    choices = {}

    for match in round_data["matches"]:
        match_id = match["id"]
        player_1 = match["player_1"]
        player_2 = match["player_2"]
        winner = match["winner"]

        if not player_1 or not player_2:
            st.markdown(
                (
                    "<div class='locked-match'>"
                    f"<strong>{match_id}</strong><br>"
                    "Waiting for picks from the earlier round"
                    "</div>"
                ),
                unsafe_allow_html=True,
            )
            continue

        with st.container(border=True):
            st.caption(match_id)

            options = ["No pick", player_1, player_2]
            selected = winner if winner in options else "No pick"

            choice = st.radio(
                f"Winner: {player_1} vs {player_2}",
                options,
                index=options.index(selected),
                key=f"picker-{player_name}-{draw_name}-{match_id}",
                label_visibility="collapsed",
            )

            if choice != "No pick":
                choices[match_id] = choice

    return choices


def render_picker_section(
    draw,
    current_picks,
    player_name,
    draw_name,
    round_start,
    round_end,
):
    bracket = build_bracket(draw["round_1"], current_picks)
    selected = {}

    tabs = st.tabs(
        [
            round_data["name"]
            for round_data in bracket[round_start:round_end]
        ]
    )

    for tab, round_data in zip(
        tabs,
        bracket[round_start:round_end],
    ):
        with tab:
            selected.update(
                render_picker_round(
                    round_data,
                    player_name,
                    draw_name,
                )
            )

    return selected


st.set_page_config(
    page_title="US Open Bracket Picker",
    page_icon="🎾",
    layout="wide",
)


st.markdown(
    """
    <style>
        .block-container {
            max-width: 2400px;
            padding-top: 1.4rem;
            padding-bottom: 3rem;
        }

        .app-banner {
            background: linear-gradient(
                110deg,
                #061B45 0%,
                #0067B1 65%,
                #00A8E8 100%
            );
            color: #FFFFFF;
            padding: 1.6rem 1.8rem;
            border-radius: 0.9rem;
            margin-bottom: 1rem;
        }

        .app-banner h1 {
            color: #FFFFFF;
            font-size: 2.15rem;
            margin: 0;
        }

        .app-banner p {
            margin: 0.35rem 0 0;
            font-size: 1rem;
            opacity: 0.9;
        }

        .round-heading {
            color: #061B45;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            border-bottom: 3px solid #00A8E8;
            padding-bottom: 0.35rem;
            margin-bottom: 0.8rem;
        }

        .bracket-match {
            background: #FFFFFF;
            border: 1px solid #C9D5E3;
            border-left: 5px solid #0067B1;
            border-radius: 0.5rem;
            box-shadow: 0 1px 3px rgba(6, 27, 69, 0.10);
            box-sizing: border-box;
            overflow: hidden;
            position: relative;
            width: 230px;
            z-index: 2;
        }

        .match-label {
            background: #E8F1F8;
            color: #5D6B82;
            font-size: 0.70rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            padding: 0.40rem 0.55rem;
        }

        .player {
            align-items: center;
            border-top: 1px solid #E5ECF3;
            box-sizing: border-box;
            color: #172B4D;
            display: flex;
            font-size: 0.90rem;
            justify-content: space-between;
            line-height: 1.15;
            min-height: 2.65rem;
            padding: 0.42rem 0.55rem;
        }

        .player-name {
            flex: 1 1 0;
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .winner-tick {
            flex: 0 0 auto;
            margin-left: 0.35rem;
        }

        .selected-player {
            background: #DFFF00;
            color: #061B45;
            font-weight: 800;
        }

        .empty-player {
            background: #F5F7FA;
            color: #7A879A;
            font-style: italic;
        }

        .locked-match {
            border: 1px dashed #A9B8C9;
            border-radius: 0.55rem;
            color: #6B7C93;
            font-size: 0.85rem;
            margin-bottom: 0.7rem;
            padding: 0.8rem;
        }

        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #C9D5E3;
            border-top: 4px solid #00A8E8;
            border-radius: 0.65rem;
            padding: 0.7rem 0.85rem;
            box-shadow: 0 1px 3px rgba(6, 27, 69, 0.08);
        }

        div[data-testid="stMetricLabel"] {
            color: #5D6B82;
            font-weight: 700;
        }

        div[data-testid="stMetricValue"] {
            color: #061B45;
        }

        .score-explainer {
            background: #EEF5FA;
            border-left: 4px solid #0067B1;
            border-radius: 0.4rem;
            color: #172B4D;
            padding: 0.85rem 1rem;
        }

        /* Horizontal draw layout */

        .true-draw-wrapper {
            background: #EEF4FB;
            border: 1px solid #C9D5E3;
            border-radius: 0.7rem;
            box-shadow: 0 2px 6px rgba(6, 27, 69, 0.06);
            box-sizing: border-box;
            height: 860px;
            overflow-x: auto;
            overflow-y: auto;
            padding: 1rem;
            position: relative;
            width: 100%;
        }

        .draw-canvas {
            height: 6700px;
            min-width: 2500px;
            position: relative;
            white-space: nowrap;
        }

        .draw-round {
            display: inline-block;
            margin-right: 80px;
            position: relative;
            vertical-align: top;
            width: 230px;
        }

        .draw-round:last-child {
            margin-right: 0;
        }

        .round-column {
            height: 6656px;
            position: relative;
            width: 230px;
        }

        .match-slot {
            left: 0;
            position: absolute;
            width: 230px;
        }

        .draw-round:not(:last-child) .round-column::after {
            background: #A9B8C9;
            bottom: 0;
            content: "";
            opacity: 0.58;
            position: absolute;
            right: -40px;
            top: 0;
            width: 2px;
        }

        .draw-round .match-slot::before {
            background: #A9B8C9;
            content: "";
            height: 2px;
            position: absolute;
            right: -40px;
            top: 50%;
            transform: translateY(-50%);
            width: 40px;
            z-index: 1;
        }

        .draw-round:last-child .match-slot::before {
            display: none;
        }

        /* Lock banner */
        .draw-locked-banner {
            background: #fff3cd;
            border: 1px solid #ffc107;
            color: #856404;
            padding: 0.75rem 1rem;
            border-radius: 0.5rem;
            margin-bottom: 1rem;
            font-weight: 600;
        }

        @media (max-width: 900px) {
            .app-banner h1 {
                font-size: 1.65rem;
            }

            .player {
                font-size: 0.82rem;
            }

            .true-draw-wrapper {
                height: 740px;
                padding: 0.7rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="app-banner">
        <h1>🎾 US Open 2026 Bracket Picker</h1>
        <p>
            Anthony vs Tom — make your predictions,
            compare picks, and follow the tournament.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    st.header("Controls")
    active_player = st.selectbox("Making picks as", PLAYERS)
    draw_name = st.selectbox("Draw", list(DATA_FILES))


draw = load_draw(DATA_FILES[draw_name])
all_picks = load_all_picks()
results = load_results(RESULTS_FILES[draw_name])

anthony_picks = all_picks.get("Anthony", {}).get(draw_name, {})
tom_picks = all_picks.get("Tom", {}).get(draw_name, {})
active_picks = all_picks.get(active_player, {}).get(draw_name, {})

anthony_bracket = build_bracket(draw["round_1"], anthony_picks)
tom_bracket = build_bracket(draw["round_1"], tom_picks)

anthony_current_picks = picks_from_bracket(anthony_bracket)
tom_current_picks = picks_from_bracket(tom_bracket)

agreements, differences, shared_matches = agreement_summary(
    anthony_current_picks,
    tom_current_picks,
)


metric_1, metric_2, metric_3, metric_4 = st.columns(4)

metric_1.metric(
    "Anthony",
    f"{len(anthony_current_picks)} / 127 picks",
    f"Champion: {champion_from_picks(anthony_current_picks)}",
)

metric_2.metric(
    "Tom",
    f"{len(tom_current_picks)} / 127 picks",
    f"Champion: {champion_from_picks(tom_current_picks)}",
)

metric_3.metric(
    "Shared picks",
    shared_matches,
    "Matches both players have picked",
)

metric_4.metric(
    "Head-to-head",
    f"{agreements} agree",
    f"{differences} different",
)


st.subheader(draw["tournament"])


(
    make_picks_tab,
    my_bracket_tab,
    head_to_head_tab,
    live_scores_tab,
    scoring_tab,
) = st.tabs(
    [
        f"Make picks — {active_player}",
        f"{active_player}'s bracket",
        "Head-to-head",
        "Live scores",
        "Scoring",
    ]
)


# --- Per-player lock helpers ---

def is_player_draw_locked(player, draw_name):
    player_data = all_picks.get(player, {})
    key = f"{draw_name}_locked"
    return bool(player_data.get(key, False))


def lock_player_draw(player, draw_name):
    if player not in all_picks:
        all_picks[player] = {}
    key = f"{draw_name}_locked"
    all_picks[player][key] = True
    save_all_picks(all_picks)


with make_picks_tab:
    st.markdown(f"## Make picks — {active_player}")
    st.caption(
        "Work through the tournament in order. "
        "A later match unlocks after both earlier winners are selected."
    )

    # Lock banner (per player, per draw)
    if is_player_draw_locked(active_player, draw_name):
        st.markdown(
            '<div class="draw-locked-banner">⚠️ Your picks for this draw are locked. No more changes allowed.</div>',
            unsafe_allow_html=True,
        )

    # Lock button row
    lock_col, spacer_col = st.columns([1, 3])
    with lock_col:
        if not is_player_draw_locked(active_player, draw_name):
            if st.button("🔒 Lock my picks for this draw", key=f"lock-{active_player}-{draw_name}"):
                lock_player_draw(active_player, draw_name)
                st.rerun()
        else:
            st.info(f"Your {draw_name} picks are locked.")

    picker_col, draw_col = st.columns([1, 2])

    with picker_col:
        st.markdown("### Pick winners")
        st.caption(
            "Use the tabs to move through rounds."
        )

        if is_player_draw_locked(active_player, draw_name):
            st.warning("Your picks for this draw are locked.")
            working_picks = dict(active_picks)
        else:
            working_picks = dict(active_picks)

            st.markdown("### Early rounds")
            early_round_picks = render_picker_section(
                draw,
                working_picks,
                active_player,
                draw_name,
                0,
                2,
            )
            working_picks.update(early_round_picks)

            st.markdown("### Middle rounds")
            middle_round_picks = render_picker_section(
                draw,
                working_picks,
                active_player,
                draw_name,
                2,
                4,
            )
            working_picks.update(middle_round_picks)

            st.markdown("### Final stages")
            final_round_picks = render_picker_section(
                draw,
                working_picks,
                active_player,
                draw_name,
                4,
                7,
            )
            working_picks.update(final_round_picks)

        save_column, clear_column = st.columns(2)

        with save_column:
            if st.button(
                "Save picks",
                type="primary",
                width="stretch",
                disabled=is_player_draw_locked(active_player, draw_name),
            ):
                all_picks.setdefault(active_player, {})[
                    draw_name
                ] = working_picks

                save_all_picks(all_picks)
                st.success(f"{active_player}'s picks saved.")

        with clear_column:
            if st.button(
                "Clear this draw",
                width="stretch",
                disabled=is_player_draw_locked(active_player, draw_name),
            ):
                all_picks.setdefault(active_player, {})[draw_name] = {}
                save_all_picks(all_picks)
                st.rerun()

        st.caption("Both players' picks are stored in `picks.json`.")

    with draw_col:
        st.markdown("### Live draw")
        st.caption(
            "This visual draw reflects your currently selected "
            "picks in this session."
        )

        live_bracket = build_bracket(
            draw["round_1"],
            working_picks,
        )

        st.markdown(
            render_true_draw_html(live_bracket, draw_name),
            unsafe_allow_html=True,
        )

        live_picks = picks_from_bracket(live_bracket)

        st.success(
            f"Predicted champion: {champion_from_picks(live_picks)}"
        )


with my_bracket_tab:
    st.markdown(f"## {active_player}'s predicted draw")
    st.caption(
        "Tennis-ball yellow marks a selected winner. "
        "Seed numbers appear in parentheses. "
        "Scroll horizontally and vertically to explore the full draw."
    )

    latest_active_picks = all_picks.get(active_player, {}).get(
        draw_name,
        {},
    )

    latest_active_bracket = build_bracket(
        draw["round_1"],
        latest_active_picks,
    )

    st.markdown(
        render_true_draw_html(latest_active_bracket, draw_name),
        unsafe_allow_html=True,
    )

    latest_picks = picks_from_bracket(latest_active_bracket)

    st.success(
        f"{active_player}'s predicted champion: "
        f"{champion_from_picks(latest_picks)}"
    )


with head_to_head_tab:
    st.markdown("## Anthony vs Tom")

    current_anthony_picks = all_picks.get("Anthony", {}).get(
        draw_name,
        {},
    )

    current_tom_picks = all_picks.get("Tom", {}).get(
        draw_name,
        {},
    )

    current_anthony_bracket = build_bracket(
        draw["round_1"],
        current_anthony_picks,
    )

    current_tom_bracket = build_bracket(
        draw["round_1"],
        current_tom_picks,
    )

    current_anthony = picks_from_bracket(current_anthony_bracket)
    current_tom = picks_from_bracket(current_tom_bracket)

    current_agreements, current_differences, current_shared = (
        agreement_summary(
            current_anthony,
            current_tom,
        )
    )

    h2h_1, h2h_2, h2h_3 = st.columns(3)

    h2h_1.metric("Matches both picked", current_shared)
    h2h_2.metric("Agreements", current_agreements)
    h2h_3.metric("Disagreements", current_differences)

    champion_1, champion_2 = st.columns(2)

    champion_1.info(
        f"**Anthony's champion**\n\n"
        f"{champion_from_picks(current_anthony)}"
    )

    champion_2.info(
        f"**Tom's champion**\n\n"
        f"{champion_from_picks(current_tom)}"
    )

    st.markdown("### Different picks")

    difference_rows = get_difference_rows(
        current_anthony,
        current_tom,
        current_anthony_bracket,
    )

    if difference_rows:
        st.dataframe(
            difference_rows,
            width="stretch",
            hide_index=True,
        )
    else:
        st.info(
            "No differences yet. This table will appear once both "
            "players save different picks for the same match."
        )


with live_scores_tab:
    st.markdown("## Live scores")

    completed_matches = sum(
        result is not None
        for result in results.values()
    )

    if completed_matches == 0:
        st.info(
            "No completed results are recorded yet. "
            "Update `results_men.json` or `results_women.json` "
            "as matches finish."
        )
    else:
        anthony_score = compute_score_for_player(
            anthony_current_picks,
            results,
            POINTS_BY_ROUND,
        )

        tom_score = compute_score_for_player(
            tom_current_picks,
            results,
            POINTS_BY_ROUND,
        )

        st.caption(f"Completed matches recorded: {completed_matches} / 127")

        score_1, score_2 = st.columns(2)

        score_1.metric(
            "Anthony — total points",
            anthony_score["total_points"],
        )

        score_2.metric(
            "Tom — total points",
            tom_score["total_points"],
        )

        st.markdown("### Points per round")

        score_rows = []

        for round_name in ROUND_NAMES:
            anthony_round = next(
                item
                for item in anthony_score["rounds"]
                if item["round_name"] == round_name
            )

            tom_round = next(
                item
                for item in tom_score["rounds"]
                if item["round_name"] == round_name
            )

            score_rows.append(
                {
                    "Round": round_name,
                    "Anthony points": anthony_round["points"],
                    "Anthony correct": anthony_round["correct"],
                    "Anthony incorrect": anthony_round["incorrect"],
                    "Tom points": tom_round["points"],
                    "Tom correct": tom_round["correct"],
                    "Tom incorrect": tom_round["incorrect"],
                }
            )

        st.dataframe(
            score_rows,
            width="stretch",
            hide_index=True,
        )

        st.caption(
            "A pick scores only when the actual result for that "
            "match has been entered in the relevant results file."
        )


with scoring_tab:
    st.markdown("## Tournament scoring")

    st.markdown(
        """
        <div class="score-explainer">
            <strong>Scoring system</strong><br>
            Points are awarded for each correct pick. The value rises
            in every round: Round 1 = 1, Round 2 = 2, Round 3 = 4,
            Round 4 = 8, Quarterfinals = 16, Semifinals = 32,
            and Final = 64.
        </div>
        """,
        unsafe_allow_html=True,
    )

    scoring_rows = [
        {
            "Round": round_name,
            "Points for correct pick": points,
        }
        for round_name, points in POINTS_BY_ROUND.items()
    ]

    st.dataframe(
        scoring_rows,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "To update scoring during the tournament, enter each actual "
        "winner into `results_men.json` or `results_women.json` "
        "using the corresponding match ID."
    )