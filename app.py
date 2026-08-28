import json
from pathlib import Path

import streamlit as st

DATA_FILES = {
    "Men's singles": "us_open_2026_men.json",
    "Women's singles": "us_open_2026_women.json",
}
PICKS_FILE = Path("picks.json")
ROUND_NAMES = [
    "Round 1",
    "Round 2",
    "Round 3",
    "Round 4",
    "Quarterfinals",
    "Semifinals",
    "Final",
]
POINTS_BY_ROUND = [1, 2, 4, 8, 16, 32, 64]


def load_draw(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)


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


def build_bracket(round_1, saved_picks):
    rounds = []
    current_matches = [[player_1, player_2] for player_1, player_2 in round_1]

    for round_index, round_name in enumerate(ROUND_NAMES):
        matches = []
        winners = []

        for match_index, (player_1, player_2) in enumerate(current_matches):
            match_id = f"R{round_index + 1}-M{match_index + 1}"
            saved_winner = saved_picks.get(match_id)
            winner = saved_winner if saved_winner in (player_1, player_2) else None

            matches.append(
                {
                    "id": match_id,
                    "player_1": player_1,
                    "player_2": player_2,
                    "winner": winner,
                }
            )
            winners.append(winner)

        rounds.append({"name": round_name, "matches": matches})

        if len(current_matches) == 1:
            break

        current_matches = [
            [winners[index], winners[index + 1]]
            for index in range(0, len(winners), 2)
        ]

    return rounds


def current_picks_from_bracket(bracket):
    return {
        match["id"]: match["winner"]
        for round_data in bracket
        for match in round_data["matches"]
        if match["winner"] is not None
    }


def predicted_champion(picks):
    return picks.get("R7-M1", "No champion picked yet")


def count_agreements(my_picks, brother_picks):
    shared_match_ids = set(my_picks).intersection(brother_picks)
    agreements = sum(
        my_picks[match_id] == brother_picks[match_id]
        for match_id in shared_match_ids
    )
    return agreements, len(shared_match_ids)


def is_placeholder(player):
    return bool(player) and player.startswith("QUALIFIER")


def render_match(match, player_name, draw_name):
    player_1 = match["player_1"]
    player_2 = match["player_2"]
    match_id = match["id"]
    winner = match["winner"]

    if not player_1 or not player_2:
        st.markdown(
            f"<div class='empty-match'><small>{match_id}</small><br>"
            "Waiting for earlier picks</div>",
            unsafe_allow_html=True,
        )
        return None

    st.markdown(f"<div class='match-id'>{match_id}</div>", unsafe_allow_html=True)

    options = ["No pick", player_1, player_2]
    selected = winner if winner in options else "No pick"

    choice = st.radio(
        f"Pick {match_id}",
        options,
        index=options.index(selected),
        key=f"{player_name}-{draw_name}-{match_id}",
        label_visibility="collapsed",
    )

    if is_placeholder(player_1) or is_placeholder(player_2):
        st.caption("Provisional Q/LL slot")

    return None if choice == "No pick" else choice


def render_round_columns(bracket, start_index, end_index, player_name, draw_name):
    visible_rounds = bracket[start_index:end_index]
    columns = st.columns(len(visible_rounds), gap="small")
    new_picks = {}

    for column, round_data in zip(columns, visible_rounds):
        with column:
            st.markdown(f"### {round_data['name']}")

            for match in round_data["matches"]:
                choice = render_match(match, player_name, draw_name)

                if choice:
                    new_picks[match["id"]] = choice

    return new_picks


def difference_rows(my_picks, brother_picks, bracket):
    round_lookup = {
        match["id"]: round_data["name"]
        for round_data in bracket
        for match in round_data["matches"]
    }

    rows = []

    for match_id in sorted(set(my_picks).intersection(brother_picks)):
        if my_picks[match_id] != brother_picks[match_id]:
            rows.append(
                {
                    "Round": round_lookup.get(match_id, ""),
                    "Match": match_id,
                    "Your pick": my_picks[match_id],
                    "Brother's pick": brother_picks[match_id],
                }
            )

    return rows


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
        }

        .match-id {
            font-size: 0.72rem;
            color: #7a7a7a;
            margin-top: 0.7rem;
            margin-bottom: -0.3rem;
        }

        .empty-match {
            border: 1px dashed #9aa0a6;
            border-radius: 0.45rem;
            color: #7a7a7a;
            padding: 0.75rem 0.55rem;
            min-height: 4.3rem;
            margin-top: 0.7rem;
        }

        div[data-testid="stRadio"] {
            margin-bottom: 0.35rem;
        }

        div[data-testid="stRadio"] label {
            font-size: 0.82rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎾 US Open 2026 Bracket Picker")
st.caption("Make your picks, compare them with your brother's, and save them as you go.")

with st.sidebar:
    st.header("Your bracket")
    player_name = st.text_input("Your name", placeholder="For example, Alex")
    draw_name = st.selectbox("Draw", list(DATA_FILES))

    st.divider()

    st.markdown("**How to use it**")
    st.markdown("- Pick a winner in Round 1")
    st.markdown("- That player becomes available in the next round")
    st.markdown("- Press Save picks when finished")
    st.markdown("- Use a different name for your brother")

if not player_name.strip():
    st.info("Enter your name in the sidebar to begin.")
    st.stop()

player_name = player_name.strip()
draw = load_draw(DATA_FILES[draw_name])
all_picks = load_all_picks()

my_saved_picks = all_picks.get(player_name, {}).get(draw_name, {})

# For now, use exactly "Brother" as the other player's name.
# We can make this configurable later.
brother_name = "Brother"
brother_picks = all_picks.get(brother_name, {}).get(draw_name, {})

bracket = build_bracket(draw["round_1"], my_saved_picks)
my_picks_before_editing = current_picks_from_bracket(bracket)

st.subheader(draw["tournament"])

agreements, shared_picks = count_agreements(
    my_picks_before_editing,
    brother_picks,
)

metric_1, metric_2, metric_3, metric_4 = st.columns(4)

metric_1.metric("Your completed picks", f"{len(my_picks_before_editing)} / 127")
metric_2.metric("Brother's completed picks", f"{len(brother_picks)} / 127")

metric_3.metric(
    "Agreements",
    f"{agreements} / {shared_picks}" if shared_picks else "No shared picks yet",
)

metric_4.metric(
    "Your predicted champion",
    predicted_champion(my_picks_before_editing),
)

st.divider()
st.markdown("## Bracket view")
st.caption(
    "Later-round matches unlock after you choose both earlier winners. "
    "The full 128-player draw is necessarily tall, so scroll down through it."
)

with st.container(border=True):
    edited_picks = render_round_columns(
        bracket,
        0,
        4,
        player_name,
        draw_name,
    )

preview_bracket = build_bracket(draw["round_1"], edited_picks)

st.markdown("## Final stages")

with st.container(border=True):
    edited_picks.update(
        render_round_columns(
            preview_bracket,
            4,
            7,
            player_name,
            draw_name,
        )
    )

all_picks.setdefault(player_name, {})[draw_name] = edited_picks
updated_bracket = build_bracket(draw["round_1"], edited_picks)

save_column, message_column = st.columns([1, 4])

with save_column:
    if st.button("Save picks", type="primary", use_container_width=True):
        save_all_picks(all_picks)
        st.success("Saved")

with message_column:
    st.caption(
        "For this local version, picks are stored in `picks.json` "
        "inside your project folder."
    )

st.divider()
st.markdown("## Head-to-head")

updated_my_picks = current_picks_from_bracket(updated_bracket)
updated_agreements, updated_shared = count_agreements(
    updated_my_picks,
    brother_picks,
)

if brother_picks:
    st.write(
        f"You and **{brother_name}** currently agree on "
        f"**{updated_agreements} of {updated_shared}** matches "
        "that you have both selected."
    )

    differences = difference_rows(
        updated_my_picks,
        brother_picks,
        updated_bracket,
    )

    if differences:
        st.dataframe(
            differences,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("No differences yet in the matches you have both picked.")
else:
    st.info(
        "The comparison table will appear after your brother enters "
        "the name `Brother`, makes picks, and saves them."
    )

st.divider()
st.markdown("## Scoring plan")
st.write(
    "We can add actual tournament results later. Correct picks would be worth "
    "1, 2, 4, 8, 16, 32, and 64 points from Round 1 through the final."
)