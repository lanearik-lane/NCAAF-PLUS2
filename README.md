# NCAAF+ — Hard Rock Bet Florida upload

Run `pip install -r requirements.txt`, then `streamlit run ncaaf_plus_2026.py`.

1. In the app, select **Download CSV template**.
2. Copy only games you see on your Hard Rock Bet **Florida** board. Add one row per game. Use school names, an Eastern kickoff in 24-hour `YYYY-MM-DD HH:MM` format, and the division (`FBS`, `FCS`, `D-II`, or `D-III`). Save as UTF-8 CSV.
3. Select **Upload your Hard Rock Bet Florida board (CSV)**. The slate shows only those rows, sorted by kickoff. Missing, empty, or invalid uploads do not show substitute games. Upload a fresh CSV whenever the sportsbook slate changes.

The app does not connect to the sportsbook. ESPN can supply scores for unambiguous matching games, but cannot add or remove matchups. A past uploaded game stays on the board. Lines, picks, and grades are model estimates, not sportsbook quotes or calibrated probabilities. Confirm current availability and prices in the sportsbook.

The old repository snapshots are not used as the uploaded board. No sportsbook API key or automated sportsbook sync is required.
