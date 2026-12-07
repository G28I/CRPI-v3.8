import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')
mapping = pd.read_csv('competition_team_player_mapping.csv')
p11 = pd.read_csv('playing_eleven.csv')

strikers = set(bbb['striker_id'].dropna().unique())
non_strikers = set(bbb['non_striker_id'].dropna().unique())
bowlers = set(bbb['bowler_id'].dropna().unique())
dismissed = set(bbb['dismissed_player_id'].dropna().unique())

all_bbb_players = strikers | non_strikers | bowlers | dismissed
mapped_players = set(mapping['player_id'].dropna().unique())
p11_players = set(p11['player_id'].dropna().unique())

print(f"Total unique player IDs in ball_by_ball: {len(all_bbb_players)}")
print(f"Total unique player IDs in mapping: {len(mapped_players)}")
print(f"Total unique player IDs in playing_eleven: {len(p11_players)}")

unmapped = all_bbb_players - mapped_players
print(f"Players in bbb but not in mapping: {len(unmapped)}")
if unmapped:
    print("Sample unmapped:", list(unmapped)[:5])

# Check player names in bbb vs mapping
name_map_bbb = dict(zip(bbb['striker_id'], bbb['striker_name']))
name_map_bbb.update(dict(zip(bbb['bowler_id'], bbb['bowler_name'])))
print(f"Mapped {len(name_map_bbb)} names directly from ball_by_ball")
