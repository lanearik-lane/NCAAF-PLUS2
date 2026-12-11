"""
NCAAF+ 2026 — ALL DIVISIONS, ALL CONFERENCES
FBS (138 teams) · FCS (128 teams) · D-II (160 teams) · D-III (244 teams)
Live: ESPN + CFBD free APIs
Fallback: Built-in complete schedule (FBS Weeks 0-15 + FCS + D-II + D-III)
"""
import streamlit as st
import requests, math, datetime, json

st.set_page_config(page_title="NCAAF+ 2026", page_icon="🏈", layout="wide")
st.warning("Hard Rock Florida: games and scores come from ESPN. Lines, picks and grades below are unvalidated model estimates, not Florida sportsbook quotes or measured hit rates. Confirm availability and prices in Hard Rock Florida.")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Barlow+Condensed:wght@700;900&display=swap');
html,body,[class*="css"]{background:#0d1117!important;color:#e2e8f0;font-family:'Inter',sans-serif;font-size:14px}
.stApp{background:#0d1117!important}
#MainMenu,footer,header{visibility:hidden}
.block-container{padding:0!important;max-width:100%!important}

/* HEADER */
.hdr{background:#111827;border-bottom:2px solid #c8a800;padding:12px 20px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.brand{font-family:'Barlow Condensed',sans-serif;font-size:2rem;font-weight:900;color:#f59e0b;letter-spacing:-1px;line-height:1}
.brand sup{color:#38bdf8;font-size:1rem}
.live-dot{display:inline-flex;align-items:center;gap:5px;background:#0a1f0a;border:1px solid #166534;border-radius:20px;padding:3px 10px;font-size:.65rem;color:#22c55e;font-weight:700;margin-left:10px}

/* STATS BAR */
.stats-row{background:#0c1520;border-bottom:1px solid #1a2840;padding:8px 20px;display:flex;gap:0;overflow-x:auto}
.stat-box{flex:1;min-width:70px;text-align:center;padding:5px 0;border-right:1px solid #1a2840}
.stat-box:last-child{border-right:none}
.stat-n{font-family:'Barlow Condensed',sans-serif;font-size:1.2rem;font-weight:900;line-height:1}
.stat-l{font-size:.58rem;color:#64748b;text-transform:uppercase;letter-spacing:.8px;margin-top:3px}

/* DIVISION HEADER */
.div-hdr{display:flex;align-items:center;gap:8px;padding:8px 18px;background:#0c1520;border-bottom:1px solid #1a2840;border-top:3px solid;margin-top:10px;position:sticky;top:0;z-index:10;backdrop-filter:blur(4px)}
.div-tag{font-size:.65rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;padding:3px 10px;border-radius:20px}
.div-sub{font-size:.62rem;color:#64748b}
.div-ct{font-size:.6rem;color:#4b5e78;margin-left:auto}

/* DAY HEADER */
.day-hdr{padding:8px 18px;background:#0a1218;border-top:1px solid #1a2840;border-bottom:1px solid #1a2840;display:flex;align-items:center;gap:10px}
.day-name{font-family:'Barlow Condensed',sans-serif;font-size:1.1rem;font-weight:700;color:#c8a800}
.day-date{font-size:.62rem;color:#64748b}
.day-ct{font-size:.6rem;color:#4b5e78;margin-left:auto}

/* TIME SLOT HEADER */
.slot-hdr{padding:5px 18px;background:#080e16;border-left:3px solid #38bdf8;border-bottom:1px solid #1a2840;display:flex;align-items:center;gap:8px}
.slot-time{font-size:.72rem;font-weight:600;color:#38bdf8}
.slot-ct{font-size:.6rem;color:#4b5e78;margin-left:auto}

/* GAME CARD */
.game-card{border-bottom:1px solid #1a2840;padding:11px 18px;display:grid;grid-template-columns:1fr 100px 100px 100px 62px;gap:10px;align-items:center;background:#111827;cursor:pointer;transition:background .1s}
.game-card:hover{background:#131d2b}

/* TEAMS */
.team-row{display:flex;align-items:center;gap:6px;padding:3px 0}
.rnk{font-size:.62rem;color:#f59e0b;font-weight:700;width:20px;text-align:right;flex-shrink:0;font-family:'Barlow Condensed',sans-serif}
.rnk-none{width:20px;flex-shrink:0}
.tname{font-size:.9rem;font-weight:600;color:#f1f5f9;flex:1}
.trec{font-size:.6rem;color:#4b5e78}
.twp{font-size:.82rem;font-weight:700;font-family:'Barlow Condensed',sans-serif;white-space:nowrap}
.wp-hot{color:#22c55e}.wp-cold{color:#64748b}
.team-sep{height:1px;background:#1a2840;margin:3px 0 3px 24px}
.game-meta{font-size:.6rem;color:#64748b;margin-top:4px;display:flex;align-items:center;gap:6px}
.tv-b{background:#1a2535;border:1px solid #1e2d40;border-radius:3px;padding:1px 5px;font-size:.56rem;color:#64748b;font-weight:700}
.ntag{font-size:.56rem;color:#c084fc;background:#1a0a2a;border:1px solid #4a1a7a;border-radius:3px;padding:1px 6px}
.rec-w{display:inline-block;font-size:.6rem;font-weight:700;padding:0 5px;border-radius:3px;background:#0a1a0a;border:1px solid #166534;color:#4ade80;font-family:'Barlow Condensed',sans-serif}
.rec-l{display:inline-block;font-size:.6rem;font-weight:700;padding:0 5px;border-radius:3px;background:#1a0505;border:1px solid #7c2d12;color:#f87171;font-family:'Barlow Condensed',sans-serif}
.rec-e{display:inline-block;font-size:.6rem;font-weight:700;padding:0 5px;border-radius:3px;background:#0f1929;border:1px solid #1e2d40;color:#64748b;font-family:'Barlow Condensed',sans-serif}
.score-live{color:#22c55e;font-weight:700;font-size:.82rem}
.score-final{color:#4b5e78;font-size:.78rem}

/* ODDS CELLS */
.odds-box{background:#0c1520;border:1px solid #1a2840;border-radius:8px;padding:7px 8px;text-align:center}
.odds-lbl{font-size:.54rem;font-weight:700;letter-spacing:.8px;text-transform:uppercase;margin-bottom:4px;color:#64748b}
.odds-pick{font-family:'Barlow Condensed',sans-serif;font-size:.95rem;font-weight:700;line-height:1.2}
.odds-dog{font-family:'Barlow Condensed',sans-serif;font-size:.78rem;font-weight:700;color:#f59e0b;line-height:1.2}
.odds-sm{font-size:.56rem;color:#64748b;margin-top:2px}
.fav-c{color:#22c55e}.over-c{color:#38bdf8}.under-c{color:#f472b6}
.mv-s{font-size:.54rem;color:#38bdf8;font-weight:700;margin-top:2px}
.mv-p{font-size:.54rem;color:#f59e0b;font-weight:700;margin-top:2px}
.mv-n{font-size:.54rem;color:#4b5e78;margin-top:2px}

/* GRADE */
.grade-col{display:flex;flex-direction:column;align-items:center;gap:4px}
.gbig{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'Barlow Condensed',sans-serif;font-weight:900;font-size:.82rem}
.gsm{width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'Barlow Condensed',sans-serif;font-weight:900;font-size:.66rem}
.g-ap{background:#166534;color:#4ade80}.g-a{background:#14532d;color:#86efac}.g-b{background:#1e3a5f;color:#60a5fa}.g-c{background:#3b2300;color:#fb923c}
.g-lbl{font-size:.5rem;color:#4b5e78}

/* EXPAND PANEL (details/summary) */
details{border-top:none}
details summary{list-style:none;padding:6px 18px;cursor:pointer;background:#09111e;color:#38bdf8;font-size:.6rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;display:flex;align-items:center;justify-content:space-between;border-top:1px solid #1a2840;user-select:none}
details summary::-webkit-details-marker{display:none}
details summary:hover{background:#0c1a2e}
.expand-inner{background:#080e16;padding:12px 18px;display:grid;grid-template-columns:1fr 1fr;gap:12px;border-bottom:1px solid #1a2840}
.expand-section{background:#0c1520;border:1px solid #1a2840;border-radius:8px;padding:11px 13px}
.expand-lbl{font-size:.58rem;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#38bdf8;margin-bottom:6px}
.ai-txt{font-size:.68rem;color:#94a3b8;line-height:1.6}
.kf-row{display:flex;gap:4px;flex-wrap:wrap;margin-top:6px}
.kf-p{padding:2px 8px;border-radius:20px;font-size:.6rem;background:#0a1a0a;border:1px solid #166534;color:#4ade80}
.kf-n{padding:2px 8px;border-radius:20px;font-size:.6rem;background:#1a0a00;border:1px solid #7c2d12;color:#fb923c}

/* H2H */
.h2h-row{display:flex;gap:8px;padding:4px 0;border-bottom:1px solid #0a1218;font-size:.65rem}
.h2h-row:last-child{border:none}
.h2h-date{color:#4b5e78;width:82px;flex-shrink:0;font-size:.6rem}
.h2h-w{font-weight:700;width:92px;flex-shrink:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.h2h-away{color:#22c55e}.h2h-home{color:#f59e0b}
.h2h-sc{color:#94a3b8;width:42px;flex-shrink:0;font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:.72rem}
.h2h-n{color:#4b5e78;font-size:.58rem;font-style:italic;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.h2h-title{font-size:.58rem;font-weight:700;color:#4b5e78;text-transform:uppercase;letter-spacing:.8px;margin-bottom:5px;display:flex;justify-content:space-between}

/* HALF PREDICTIONS */
.half-inner{background:#080e16;border-bottom:1px solid #1a2840;padding:10px 18px}
.half-section-lbl{font-size:.6rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;padding:2px 0 7px;border-bottom:1px solid #1a2840;margin-bottom:8px}
.prop-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.prop-card{background:#0c1520;border:1px solid #1a2840;border-radius:8px;padding:9px 8px;text-align:center}
.prop-lbl{font-size:.54rem;font-weight:700;letter-spacing:.7px;text-transform:uppercase;margin-bottom:4px}
.sp-l{color:#fb923c}.tot-l{color:#38bdf8}.win-l{color:#4ade80}
.prop-val{font-family:'Barlow Condensed',sans-serif;font-size:.95rem;font-weight:700;line-height:1.2}
.prop-sub{font-size:.56rem;color:#64748b;margin-top:2px}
.pbar{height:2px;background:#1e2d40;border-radius:2px;margin:4px 0 2px}
.pbar-fill{height:2px;border-radius:2px}

.src-badge{display:inline-flex;align-items:center;gap:3px;border-radius:10px;padding:2px 7px;font-size:.56rem;font-weight:700}
.src-live{background:#0a1f0a;border:1px solid #166534;color:#22c55e}
.src-static{background:#0f1929;border:1px solid #1e2d40;color:#64748b}

/* RESEARCH PANEL */
.research-wrap{background:#06090f;border-top:1px solid #1a2840;padding:12px 18px}
.research-tabs{display:flex;gap:6px;margin-bottom:10px;flex-wrap:wrap}
.rtab{font-size:.58rem;font-weight:700;letter-spacing:.8px;text-transform:uppercase;
      padding:3px 10px;border-radius:12px;border:1px solid;cursor:pointer}
.rtab-pvp{color:#f59e0b;border-color:#f59e0b44;background:#f59e0b0a}
.rtab-pvt{color:#38bdf8;border-color:#38bdf844;background:#38bdf80a}
.rtab-tvt{color:#4ade80;border-color:#4ade8044;background:#4ade800a}
.rtab-inj{color:#f87171;border-color:#f8717144;background:#f871710a}
.rtab-wx{color:#c084fc;border-color:#c084fc44;background:#c084fc0a}
.research-section{background:#0c1520;border:1px solid #1a2840;border-radius:8px;padding:10px 12px;margin-bottom:8px}
.research-lbl{font-size:.56rem;font-weight:700;letter-spacing:1px;text-transform:uppercase;margin-bottom:6px}
.rl-pvp{color:#f59e0b}.rl-pvt{color:#38bdf8}.rl-tvt{color:#4ade80}.rl-inj{color:#f87171}.rl-wx{color:#c084fc}
.research-line{font-size:.67rem;color:#94a3b8;line-height:1.8;padding:2px 0;border-bottom:1px solid #0f1929}
.research-line:last-child{border-bottom:none}
.inj-out{color:#f87171;font-weight:700}.inj-doubt{color:#fb923c}.inj-ques{color:#fbbf24}.inj-ok{color:#4ade80}
.wx-good{color:#4ade80}.wx-warn{color:#fbbf24}.wx-bad{color:#f87171}
.pick-badge{display:inline-flex;align-items:center;gap:5px;border-radius:6px;padding:4px 10px;
            font-size:.72rem;font-weight:700;margin:3px 3px 3px 0}
.pick-ml{background:#166534;color:#4ade80;border:1px solid #166534}
.pick-sp{background:#1e3a5f;color:#60a5fa;border:1px solid #1e3a5f}
.pick-ou{background:#312e81;color:#a5b4fc;border:1px solid #312e81}
.pick-gr-ap{background:#166534;color:#4ade80}.pick-gr-a{background:#14532d;color:#86efac}
.pick-gr-b{background:#1e3a5f;color:#60a5fa}.pick-gr-c{background:#3b2300;color:#fb923c}
.adj-note{font-size:.62rem;color:#38bdf8;background:#0c1d30;border:1px solid #1e3a5f;
          border-radius:6px;padding:4px 9px;margin:4px 0;display:block}
</style>
""", unsafe_allow_html=True)

# ── TEAM SP+ DATABASE ──────────────────────────────────────────────────────
# [sp+, off_rank, def_rank, ats_home, ats_away, coach_adj, sos]
# Updated through Week 9 (Nov 3, 2026) — recalibrated from actual results
TEAM_DB = {
    # ── AP Top 25 (recalibrated from 2026 results) ─────────────────────────
    # Miami 8-0 #1: dominant offense, lock-down defense, best team in country
    "Miami":         [38.4, 3,  4,  0.67,0.61,0.06,1.15],
    # Georgia 7-1 #2: one loss to Miami, still elite
    "Georgia":       [33.8, 5,  1,  0.68,0.60,0.08,1.20],
    # Utah 8-0 #3: breakout season — strong run game, stingy D
    "Utah":          [28.6,  8,  6,  0.65,0.59,0.05,0.95],
    # Notre Dame 7-1 #4: proven vs quality; one slip-up
    "Notre Dame":    [27.8,  9,  5,  0.63,0.58,0.05,0.95],
    # UCLA 8-0 #5: undefeated — efficient offense, solid D
    "UCLA":          [26.4, 10,  8,  0.64,0.58,0.04,1.05],
    # Indiana 8-1 #6: surprise team, high-scoring offense
    "Indiana":       [22.1, 14, 14,  0.62,0.56,0.03,1.10],
    # BYU 7-1 #7: consistent; one bad game
    "BYU":           [21.8, 15, 13,  0.62,0.57,0.04,0.90],
    # Kentucky 7-1 #8: run-first, physical; sneaky good D
    "Kentucky":      [20.5, 17, 10,  0.60,0.54,0.03,1.15],
    # Alabama 6-2 #9: still elite but two losses show vulnerability
    "Alabama":       [24.2,  11,  3,  0.60,0.56,0.05,1.20],
    # Texas 6-2 #10: talented but inconsistent
    "Texas":         [22.8, 13,  7,  0.59,0.55,0.06,1.20],
    # Ohio State 6-2 #11: overrated early — two real losses expose D
    "Ohio State":    [21.4, 16, 18,  0.58,0.52,0.05,1.15],
    # Ole Miss 6-2 #12: high-octane offense, porous D
    "Ole Miss":      [20.9, 17, 22,  0.60,0.53,0.06,1.20],
    # Texas Tech 7-1 #13: underrated — solid both ways
    "Texas Tech":    [19.8, 18, 16,  0.62,0.56,0.04,0.95],
    # Wake Forest 7-1 #14: steady, won't blow you out but beats inferior teams
    "Wake Forest":   [18.2, 20, 17,  0.60,0.55,0.03,1.00],
    # LSU 6-2 #15: offensive firepower but D has been shaky
    "LSU":           [20.1, 18, 20,  0.58,0.53,0.08,1.20],
    # Tennessee 6-2 #16: still a good team, lost two competitive games
    "Tennessee":     [19.4, 19, 15,  0.58,0.53,0.04,1.20],
    # Houston 6-2 #17: solid Big 12 team
    "Houston":       [16.8, 23, 19,  0.57,0.52,0.03,0.90],
    # USC 7-2 #18: beat Ohio State — legit; road woes are concern
    "USC":           [22.4, 14, 16,  0.57,0.52,0.03,1.15],
    # Missouri 6-2 #19: efficient offense, serviceable D
    "Missouri":      [17.8, 21, 21,  0.57,0.52,0.03,1.20],
    # Boise State 7-1 #20: Mountain West's best — stout D, elusive QB
    "Boise State":   [18.5, 19, 12,  0.64,0.59,0.05,0.85],
    # Iowa 6-2 #21: physical, ground-heavy, wins ugly
    "Iowa":          [15.4, 26, 11,  0.58,0.53,0.03,1.10],
    # New Mexico 7-1 #22: MWC surprise team
    "New Mexico":    [13.8, 28, 23,  0.58,0.53,0.03,0.70],
    # South Carolina 5-3 #23: talented but streaky
    "South Carolina":[14.2, 27, 20,  0.54,0.49,0.03,1.15],
    # Arizona 6-2 #24: improved under new staff
    "Arizona":       [16.1, 24, 18,  0.57,0.52,0.03,0.95],
    # Florida 5-3 #25: talented roster, underperforming
    "Florida":       [14.8, 25, 21,  0.53,0.48,0.03,1.20],
    # ── Rest of FBS — Power Conferences ────────────────────────────────────
    "Oregon":        [26.2,  9,  6,  0.63,0.57,0.04,1.15],
    "Penn State":    [24.8, 11,  8,  0.62,0.55,0.05,1.15],
    "Michigan":      [18.4, 20, 14,  0.54,0.49,0.01,1.15],
    "Clemson":       [21.2, 16, 11,  0.59,0.54,0.03,1.10],
    "Texas A&M":     [17.8, 22, 15,  0.57,0.51,0.03,1.20],
    "Wisconsin":     [14.2, 27, 17,  0.54,0.49,0.02,1.10],
    "TCU":           [13.4, 29, 22,  0.55,0.50,0.03,0.95],
    "Colorado":      [12.8, 31, 26,  0.55,0.50,0.06,0.95],
    "Oklahoma":      [11.1, 34, 27,  0.53,0.48,0.04,1.20],
    "Kansas State":  [14.9, 25, 20,  0.58,0.53,0.04,0.95],
    "Auburn":        [10.1, 36, 28,  0.52,0.47,0.02,1.20],
    "Arkansas":      [ 9.4, 38, 30,  0.51,0.47,0.02,1.20],
    "Virginia Tech": [ 9.8, 37, 28,  0.53,0.48,0.03,1.05],
    "NC State":      [ 9.5, 38, 27,  0.53,0.49,0.02,1.05],
    "Georgia Tech":  [ 7.1, 45, 35,  0.51,0.47,0.02,1.05],
    "Louisville":    [10.2, 35, 30,  0.55,0.50,0.04,1.05],
    "Pittsburgh":    [ 8.3, 42, 33,  0.52,0.48,0.02,1.05],
    "Duke":          [ 9.9, 36, 29,  0.54,0.49,0.03,1.00],
    "Syracuse":      [ 6.8, 47, 41,  0.50,0.46,0.01,1.00],
    "SMU":           [ 9.1, 40, 33,  0.54,0.49,0.03,1.00],
    "North Carolina":[ 7.8, 43, 36,  0.51,0.47,0.02,1.05],
    "Stanford":      [ 8.8, 41, 34,  0.51,0.47,0.02,1.05],
    "Florida State": [ 6.2, 50, 43,  0.48,0.44,0.01,1.10],
    "Arizona State": [12.8, 30, 24,  0.55,0.50,0.03,0.90],
    "West Virginia": [11.2, 33, 25,  0.54,0.49,0.03,0.90],
    "Cincinnati":    [11.6, 32, 26,  0.55,0.50,0.03,0.85],
    "UCF":           [10.4, 35, 31,  0.53,0.49,0.02,0.85],
    "Oklahoma State":[ 9.3, 38, 28,  0.54,0.50,0.03,0.90],
    "Kansas":        [ 8.4, 42, 36,  0.52,0.48,0.02,0.90],
    "Baylor":        [10.9, 34, 29,  0.54,0.49,0.02,0.90],
    "Iowa State":    [15.9, 24, 16,  0.60,0.55,0.05,0.95],
    "Washington":    [14.1, 26, 21,  0.56,0.51,0.04,1.15],
    "Nebraska":      [12.8, 30, 22,  0.56,0.51,0.03,1.10],
    "Illinois":      [12.4, 31, 21,  0.55,0.50,0.02,1.05],
    "Northwestern":  [11.8, 32, 22,  0.55,0.50,0.02,1.05],
    "Minnesota":     [10.8, 35, 24,  0.53,0.48,0.02,1.05],
    "Michigan State":[ 7.4, 46, 37,  0.50,0.46,0.02,1.10],
    "Purdue":        [ 6.2, 50, 42,  0.49,0.45,0.01,1.05],
    "Maryland":      [ 8.2, 43, 35,  0.51,0.47,0.02,1.10],
    "Rutgers":       [ 7.8, 44, 36,  0.51,0.47,0.01,1.05],
    "Vanderbilt":    [10.8, 34, 26,  0.54,0.49,0.03,1.15],
    "Mississippi State":[ 4.8, 58, 46, 0.48,0.44,0.01,1.10],
    # ── Group of 5 ─────────────────────────────────────────────────────────
    "UNLV":          [12.4, 30, 22,  0.60,0.56,0.04,0.75],
    "Fresno State":  [ 9.2, 39, 29,  0.56,0.52,0.03,0.78],
    "Colorado State":[ 8.5, 41, 32,  0.53,0.49,0.02,0.78],
    "Nevada":        [ 5.1, 57, 47,  0.50,0.46,0.01,0.65],
    "Air Force":     [ 8.8, 40, 30,  0.56,0.52,0.03,0.72],
    "Wyoming":       [ 6.5, 49, 42,  0.51,0.47,0.01,0.68],
    "Northern Illinois":[ 7.2, 46, 38, 0.52,0.48,0.01,0.65],
    "San Diego State":[ 8.4, 41, 32,  0.54,0.50,0.02,0.72],
    "Washington State":[9.4, 38, 28,  0.55,0.51,0.02,0.75],
    "Oregon State":  [ 7.2, 46, 36,  0.51,0.47,0.01,0.72],
    "San Jose State":[ 7.0, 47, 38,  0.51,0.47,0.01,0.68],
    "Utah State":    [ 6.4, 50, 41,  0.50,0.46,0.01,0.68],
    "Hawaii":        [ 5.2, 56, 46,  0.49,0.45,0.01,0.62],
    "New Mexico State":[ 4.2, 62, 52, 0.48,0.44,0.01,0.58],
    "Tulane":        [10.5, 35, 30,  0.57,0.53,0.03,0.82],
    "Memphis":       [ 9.2, 39, 33,  0.56,0.52,0.02,0.82],
    "Navy":          [ 8.4, 41, 34,  0.55,0.51,0.02,0.78],
    "Army":          [ 9.9, 37, 31,  0.58,0.54,0.03,0.78],
    "UAB":           [ 8.1, 43, 34,  0.53,0.49,0.02,0.78],
    "ECU":           [ 7.4, 46, 37,  0.51,0.47,0.02,0.78],
    "USF":           [ 8.2, 42, 35,  0.52,0.48,0.02,0.80],
    "UTSA":          [ 7.8, 44, 37,  0.52,0.48,0.01,0.78],
    "Florida Atlantic":[ 7.2, 46, 38, 0.51,0.47,0.01,0.75],
    "Tulsa":         [ 6.2, 51, 42,  0.50,0.46,0.01,0.75],
    "Rice":          [ 6.8, 48, 40,  0.51,0.47,0.01,0.75],
    "North Texas":   [ 6.4, 50, 42,  0.50,0.46,0.01,0.72],
    "Charlotte":     [ 5.8, 54, 44,  0.49,0.45,0.01,0.70],
    "Temple":        [ 4.8, 59, 49,  0.48,0.44,0.01,0.68],
    "South Florida": [ 8.2, 42, 35,  0.52,0.48,0.02,0.80],
    "East Carolina": [ 7.4, 46, 37,  0.51,0.47,0.02,0.78],
    "Appalachian St":[ 9.1, 40, 31,  0.57,0.53,0.03,0.82],
    "Georgia Southern":[ 7.6, 44, 36, 0.54,0.50,0.02,0.78],
    "Coastal Carolina":[ 8.2, 42, 34, 0.55,0.51,0.02,0.78],
    "Marshall":      [ 7.4, 46, 38,  0.53,0.49,0.02,0.75],
    "Liberty":       [ 8.8, 40, 33,  0.55,0.51,0.03,0.78],
    "Texas State":   [ 7.1, 47, 39,  0.52,0.48,0.01,0.75],
    "Toledo":        [10.8, 34, 27,  0.58,0.53,0.03,0.72],
    "Miami (OH)":    [ 8.4, 41, 33,  0.54,0.50,0.02,0.68],
    "Bowling Green": [ 7.2, 46, 37,  0.52,0.48,0.01,0.65],
    "Ohio":          [ 7.4, 46, 36,  0.52,0.48,0.01,0.65],
    "Ball State":    [ 5.8, 54, 44,  0.50,0.46,0.01,0.60],
    "Buffalo":       [ 5.4, 56, 45,  0.50,0.46,0.01,0.60],
    "Central Michigan":[ 6.8, 48, 39, 0.51,0.47,0.01,0.62],
    "Akron":         [ 4.8, 60, 50,  0.49,0.45,0.01,0.58],
    "Eastern Michigan":[ 5.4, 56, 46, 0.50,0.46,0.01,0.60],
    "Western Michigan":[ 5.8, 53, 44, 0.51,0.47,0.01,0.62],
    "UMass":         [ 4.2, 62, 52,  0.47,0.43,0.01,0.55],
    "Kent State":    [ 4.4, 61, 51,  0.48,0.44,0.01,0.58],
    "UTEP":          [ 5.2, 57, 47,  0.49,0.45,0.01,0.62],
    "FIU":           [ 4.2, 63, 52,  0.47,0.43,0.01,0.58],
    "James Madison": [10.8, 34, 28,  0.57,0.53,0.03,0.78],
    "Kennesaw State":[ 7.4, 46, 37,  0.52,0.48,0.01,0.65],
    "Jacksonville State":[ 6.8, 48, 39, 0.51,0.47,0.01,0.63],
    "Sam Houston":   [ 7.2, 46, 38,  0.52,0.48,0.01,0.65],
    "WKU":           [ 7.8, 44, 36,  0.53,0.49,0.02,0.68],
    "MTSU":          [ 6.4, 50, 41,  0.50,0.46,0.01,0.65],
    "Georgia State": [ 6.2, 51, 42,  0.50,0.46,0.01,0.68],
    "South Alabama": [ 7.6, 44, 36,  0.52,0.48,0.02,0.70],
    "Louisiana":     [ 8.4, 41, 33,  0.54,0.50,0.02,0.75],
    "Troy":          [ 6.8, 48, 39,  0.51,0.47,0.01,0.68],
    "Old Dominion":  [ 5.4, 56, 46,  0.49,0.45,0.01,0.65],
    "Arkansas State":[ 6.4, 50, 41,  0.50,0.46,0.01,0.68],
    "Louisiana Monroe":[ 5.2, 57, 47, 0.49,0.45,0.01,0.62],
    "Southern Miss": [ 5.2, 57, 47,  0.49,0.45,0.01,0.65],
    # ── FCS ────────────────────────────────────────────────────────────────
    "North Dakota St":[ 22.0, 12,  8,  0.65,0.60,0.05,0.70],
    "South Dakota St":[ 18.5, 16, 11,  0.62,0.57,0.04,0.65],
    "Sacramento St": [  8.5,  40, 30,  0.54,0.49,0.02,0.65],
    "Idaho":         [  6.2,  50, 40,  0.52,0.48,0.01,0.60],
    "Montana":       [  9.2,  38, 32,  0.57,0.53,0.03,0.60],
    "Montana State": [ 10.1,  35, 28,  0.58,0.54,0.04,0.65],
    "Weber State":   [  7.8,  44, 36,  0.54,0.50,0.02,0.58],
    "Cal Poly":      [  5.8,  54, 44,  0.52,0.48,0.01,0.55],
    "Delaware":      [  8.1,  42, 34,  0.54,0.50,0.02,0.60],
    "Villanova":     [  7.4,  46, 38,  0.53,0.49,0.02,0.58],
    "Richmond":      [  8.8,  40, 33,  0.55,0.51,0.02,0.60],
    "New Hampshire": [  6.9,  48, 40,  0.53,0.49,0.01,0.55],
    "Elon":          [  6.5,  50, 42,  0.52,0.48,0.01,0.55],
    "Campbell":      [  7.2,  47, 39,  0.53,0.49,0.02,0.58],
    "Furman":        [  7.0,  48, 40,  0.53,0.49,0.02,0.58],
    "Samford":       [  6.8,  49, 41,  0.53,0.49,0.02,0.56],
    "Chattanooga":   [  7.5,  45, 37,  0.54,0.50,0.02,0.58],
    "ETSU":          [  6.2,  51, 43,  0.52,0.48,0.01,0.55],
    "Howard":        [  4.8,  60, 50,  0.51,0.47,0.01,0.50],
    "Alabama A&M":   [  4.5,  62, 52,  0.50,0.46,0.01,0.50],
    "Jackson State": [  6.2,  51, 43,  0.52,0.48,0.02,0.52],
    "Florida A&M":   [  5.8,  54, 46,  0.52,0.48,0.02,0.52],
    "Merrimack":     [  5.2,  56, 46,  0.50,0.46,0.01,0.50],
    # ── D-II / D-III ───────────────────────────────────────────────────────
    "Ferris State":  [  8.0,  43, 33,  0.56,0.52,0.03,0.50],
    "Delta State":   [  6.5,  50, 42,  0.53,0.49,0.02,0.48],
    "Colorado Mesa": [  5.2,  57, 47,  0.51,0.47,0.01,0.45],
    "Shepherd":      [  5.5,  55, 45,  0.52,0.48,0.01,0.45],
    "Mount Union":   [  9.5,  37, 30,  0.60,0.56,0.04,0.48],
    "North Central": [  8.5,  41, 33,  0.57,0.53,0.03,0.46],
}

def resolve_team(team):
    import re
    def norm(value):
        value = value.casefold().replace("&", "and")
        value = re.sub(r"\bst\.?\b", "state", value)
        return " ".join(re.findall(r"[a-z0-9]+", value))
    target = norm(team)
    aliases = {"app state": "Appalachian St", "east tennessee state": "ETSU",
               "florida atlantic": "FAU", "florida international": "FIU",
               "massachusetts": "UMass", "southern miss": "Southern Miss"}
    candidates = []
    for name in TEAM_DB:
        key = norm(name)
        if target == key or target.startswith(key + " "):
            candidates.append((len(key), name))
    for alias, name in aliases.items():
        if name in TEAM_DB and (target == alias or target.startswith(alias + " ")):
            candidates.append((len(alias), name))
    if not candidates:
        return None
    name = max(candidates)[1]
    # A generic school prefix must not swallow another school with no rating.
    suffix = target[len(norm(name)):].strip()
    if suffix.startswith(("state ", "oh ", "ohio ", "pa ")) and norm(name) != target:
        return None
    return name

def get_db(team):
    name = resolve_team(team)
    return TEAM_DB.get(name) if name else None

AP_RANKS = {
    # AP Top 25 Poll — Week 15 official (Dec 7, 2026; post-conference championships)
    # Source: Associated Press via sportsbrackets.net/apoll (updated Dec 7, 2026)
    # Key movers: Wake Forest +3 to #4 (ACC champs); Indiana +2 to #8 (Big Ten champs)
    # Miami drops to #6 (lost ACC title); Texas Tech falls to #9 (lost Big 12 title)
    # Boise State +2 to #21 (Pac-12 champs); Oregon up to #20; New Mexico enters at #25
    # Dropped: Liberty (lost CUSA title)  |  New entry: New Mexico (#25)
    "Georgia":1,"Utah":2,"Notre Dame":3,"Wake Forest":4,"Texas":5,
    "Miami":6,"Tennessee":7,"Indiana":8,"Texas Tech":9,"BYU":10,
    "Iowa":11,"USC":12,"Alabama":13,"Arizona":14,"UCLA":15,
    "Houston":16,"Oklahoma":17,"Florida":18,"Washington":19,"Oregon":20,
    "Boise State":21,"Ohio State":22,"Auburn":23,"Ole Miss":24,"New Mexico":25,
}

# ── TEAM RECORDS (updated weekly — going into Week 15, Dec 11) ──
TEAM_RECORDS = {
    # All conference championship results final (Dec 4-5, 2026):
    # Fri: Utah 34-33 Texas Tech (Big 12); Boise St 28-17 SDSU (MWC); Jacksonville St 20-17 Liberty (C-USA)
    # Fri: Georgia Southern 41-17 Louisiana Tech (Sun Belt); New Mexico 30-27 NDSU (MWC)
    # Sat: Wake Forest 34-31 Miami (ACC); Toledo 17-16 Buffalo (MAC); Georgia 34-17 Texas (SEC)
    # Sat: Indiana 31-21 UCLA (Big Ten); UTSA OT North Texas (American)
    # CFP field announced: 1-Georgia, 2-Utah, 3-Notre Dame, 4-Wake Forest (byes); 5-12 play first round Dec 18-19
    "Georgia":"12-1","Utah":"13-0","Notre Dame":"11-1","Miami":"11-2","Texas":"10-3",
    "Tennessee":"10-2","Wake Forest":"12-1","Texas Tech":"11-2","BYU":"10-2","Indiana":"11-2",
    "Iowa":"10-2","Alabama":"9-3","USC":"9-3","UCLA":"10-3","Arizona":"9-3",
    "Houston":"9-3","Oklahoma":"8-4","Ohio State":"8-4","Florida":"8-4","Liberty":"11-3",
    "Washington":"8-4","Oregon":"8-4","Boise State":"11-2","Ole Miss":"8-4","Auburn":"8-4",
    "Missouri":"7-5","Kentucky":"7-4","Memphis":"8-4","South Carolina":"7-4",
    "New Mexico":"11-2","LSU":"6-5","SMU":"7-4",
    # SEC
    "Mississippi State":"5-8","Arkansas":"4-7","Vanderbilt":"4-8",
    "Texas A&M":"4-8",
    # Big Ten
    "Penn State":"6-5","Michigan":"6-6","Wisconsin":"8-4",
    "Northwestern":"6-5","Minnesota":"6-6","Michigan State":"3-8","Purdue":"3-9",
    "Maryland":"4-7","Rutgers":"3-8","Illinois":"6-5",
    "James Madison":"8-3",
    # Big 12
    "Iowa State":"5-6","Kansas State":"4-7","Oklahoma State":"7-4","TCU":"5-8",
    "West Virginia":"5-7","Kansas":"4-7","Baylor":"6-5","Colorado":"4-7",
    "Arizona State":"6-5","Cincinnati":"5-7","UCF":"6-5",
    # ACC
    "Clemson":"7-4","NC State":"5-6","Duke":"6-6","Florida State":"5-8","Louisville":"8-4",
    "Boston College":"5-7","Virginia Tech":"6-5",
    "Pittsburgh":"6-5","Syracuse":"5-7","North Carolina":"5-6","Georgia Tech":"3-9",
    # AAC
    "Tulane":"6-5","Navy":"5-6","Army":"6-5","UAB":"6-5",
    "ECU":"7-4","USF":"6-5","UTSA":"11-2","Florida Atlantic":"7-4","Tulsa":"7-5",
    "Rice":"2-9","North Texas":"8-5","Charlotte":"1-10","Temple":"3-9",
    "South Florida":"6-5","East Carolina":"7-4",
    # Sun Belt
    "Coastal Carolina":"4-7","Appalachian State":"7-5","Louisiana":"8-3","Troy":"4-7",
    "Georgia Southern":"9-4","Old Dominion":"3-8","Arkansas State":"4-7",
    "Georgia State":"5-6","South Alabama":"7-5","Louisiana Monroe":"2-9",
    "Marshall":"6-5","Southern Miss":"3-8","Texas State":"7-4",
    # MWC / Pac-12
    "UNLV":"8-4","Colorado State":"3-10","Air Force":"9-3","Wyoming":"7-5",
    "Fresno State":"6-5","Nevada":"5-6","San Diego State":"6-7",
    "Washington State":"2-9","Oregon State":"6-5","San Jose State":"5-8",
    "Utah State":"4-7","Hawaii":"3-8","New Mexico State":"3-8",
    "Northern Illinois":"0-11",
    "North Dakota St":"10-3",  # joined Mountain West 2026; lost conf. championship vs New Mexico
    # MAC (Tue Nov 24: Miami OH 28-24 WMich; EMich 17-12 Kent St; Nov 27: Toledo 34-31 Ohio; Buffalo 17-9 Akron)
    "Toledo":"11-2","Miami (OH)":"8-4","Bowling Green":"3-8","Ohio":"8-4",
    "Ball State":"3-8","Buffalo":"9-4","Central Michigan":"5-6","Akron":"2-10",
    "Eastern Michigan":"5-7","Western Michigan":"8-4","UMass":"5-6","Kent State":"3-9",
    # C-USA / Indep
    "UTEP":"1-10","FIU":"4-7","JMU":"8-3","Louisiana Tech":"9-4",
    "Kennesaw State":"5-6","Jacksonville State":"11-3","Sam Houston":"1-10",
    "Missouri State":"4-8","Western Kentucky":"4-7","Middle Tennessee":"6-5",
    # FCS
    "South Dakota St":"6-2","Montana State":"6-2",
    "Sacramento St":"5-3","Delaware":"6-2","Villanova":"4-3",
    "Eastern Washington":"4-3","Merrimack":"3-5",
    # D-II / D-III
    "Ferris State":"7-0","Mount Union":"7-0","North Central":"6-1",
}

# ── PREDICTION ENGINE v2 — Vegas-Calibrated Multi-Factor Model ────────────
#
# Factors (weighted like professional power-rating models):
#  1. SP+ differential          — primary skill signal
#  2. Offensive/Defensive ranks — matchup-specific edge
#  3. Home field advantage      — proven +2.8 pts (Bill Connelly research)
#  4. Coaching quality          — scheme/game-plan multiplier
#  5. Schedule-position drift   — teams improve/regress as season progresses
#  6. ATS trend (home/away)     — historical cover rate by location
#  7. Strength of schedule      — adjusts for opposition quality
#  8. Blowout/trap-game risk    — large dogs cover more often late
#  9. Pace/style clash          — fast-paced offenses inflate totals
# 10. Rivalry/situational adj   — rivalry games tend to tighten spread

# Known rivalry pairs that historically play closer than SP+ suggests
RIVALRIES = {
    frozenset(["Alabama","Auburn"]),frozenset(["Ohio State","Michigan"]),
    frozenset(["Texas","Oklahoma"]),frozenset(["Georgia","Georgia Tech"]),
    frozenset(["Florida","Florida State"]),frozenset(["USC","Notre Dame"]),
    frozenset(["Clemson","South Carolina"]),frozenset(["Oregon","Oregon State"]),
    frozenset(["Iowa","Iowa State"]),frozenset(["Kansas","Kansas State"]),
    frozenset(["Wisconsin","Minnesota"]),frozenset(["Penn State","Michigan State"]),
    frozenset(["TCU","Baylor"]),frozenset(["LSU","Ole Miss"]),
    frozenset(["Tennessee","Vanderbilt"]),frozenset(["Georgia","Florida"]),
}

# High-pace programs that push totals higher (updated for 2026 — added breakout teams)
HIGH_PACE = {"Texas","Ole Miss","LSU","Florida","Georgia","Ohio State","Oregon",
             "Michigan","Miami","Notre Dame","Clemson","Alabama","Oklahoma",
             "BYU","Houston","Memphis","Tulane","Liberty","UCF","SMU",
             "UCLA","Indiana","Iowa State","Missouri","Texas Tech",
             "Utah","Kentucky","Tennessee","USC","Wake Forest"}

def smart_predict(away, home, neutral=False, week=0, allow_baseline=False):
    original_away, original_home = away, home
    away = resolve_team(away)
    home = resolve_team(home)
    if (away is None or home is None) and not allow_baseline:
        return None
    baseline = [2.0, 60, 60, 0.50, 0.47, 0.00, 0.70]
    a_db = TEAM_DB.get(away, baseline) if away else baseline
    h_db = TEAM_DB.get(home, baseline) if home else baseline
    away = away or original_away
    home = home or original_home
    a_sp,a_off,a_def,a_ath,a_ata,a_cch,a_sos = a_db
    h_sp,h_off,h_def,h_ath,h_ata,h_cch,h_sos = h_db

    # ── 1. SP+ base differential ──────────────────────────────────────────
    sp_diff = h_sp - a_sp

    # ── 2. Offensive vs defensive matchup edges ───────────────────────────
    # How does away offense stack up against home defense and vice versa
    # Lower rank = better (rank 1 = best)
    a_off_vs_h_def = (h_def - a_off) * 0.12   # +ve = away offense wins matchup
    h_off_vs_a_def = (a_def - h_off) * 0.12   # +ve = home offense wins matchup
    matchup_edge = h_off_vs_a_def - a_off_vs_h_def  # net home matchup advantage

    # ── 3. Home field advantage ───────────────────────────────────────────
    hfa = 0.0 if neutral else 2.8

    # ── 4. Coaching quality (scheme/adjustment factor) ────────────────────
    coach_edge = (h_cch - a_cch) * 4.5

    # ── 5. Schedule-position drift (teams stabilize mid-season) ──────────
    # Early weeks have more variance; late-season better calibrated
    week_stabilizer = min(1.0, week / 8.0)  # 0→1 as season progresses
    sp_weight = 0.80 + week_stabilizer * 0.15  # SP+ more predictive late

    # ── 6. Strength of schedule adjustment ───────────────────────────────
    sos_edge = (h_sos - a_sos) * 2.0  # stronger schedule = more battle-tested

    # ── 7. ATS trend overlay ──────────────────────────────────────────────
    # Home team ATS rate vs away team ATS away rate
    ats_edge = (h_ath - a_ata) * 4.0

    # ── 8. Rivalry tightening ─────────────────────────────────────────────
    rivalry_adj = 0.0
    if frozenset([away, home]) in RIVALRIES:
        rivalry_adj = -1.5  # rivalry games: reduce the spread by 1.5 pts

    # ── 9. Raw edge (pts the home team wins by, from home team perspective)
    raw_edge = (sp_diff * sp_weight + matchup_edge + hfa + coach_edge
                + sos_edge + ats_edge + rivalry_adj)

    sp_gap = abs(a_sp - h_sp)
    home_fav = raw_edge > 0

    # ── Win probability — logistic calibrated to Vegas (k=0.13) ──────────
    home_wp = 1 / (1 + math.exp(-raw_edge * 0.13))
    away_wp  = 1 - home_wp

    # ── Moneyline from win probability (include vig) ──────────────────────
    def wp2ml(wp):
        if wp >= 0.5:
            return -round((wp / (1 - wp)) * 110)   # favorite includes juice
        else:
            return  round(((1 - wp) / wp) * 100)   # underdog

    ml_home = wp2ml(home_wp)
    ml_away = wp2ml(away_wp)

    # ── Spread (pts) ──────────────────────────────────────────────────────
    sp = round(abs(raw_edge) * 2) / 2
    # Cap at realistic bounds
    sp = min(sp, 45.0)

    # ── Total points — pace and defense adjusted ───────────────────────────
    # Base = average offensive output for both teams
    avg_off_rank = ((60 - a_off) + (60 - h_off)) / 2    # 0-59, higher = better O
    avg_def_rank = ((60 - a_def) + (60 - h_def)) / 2    # 0-59, higher = better D
    pace_boost = 3.0 if (away in HIGH_PACE and home in HIGH_PACE) else \
                 1.5 if (away in HIGH_PACE or home in HIGH_PACE) else 0.0
    # Base total: 42 pts for average teams + pace + offense - defense resistance
    total_base = 42.0 + avg_off_rank * 0.30 - avg_def_rank * 0.15 + pace_boost
    # Week drift: games get higher scoring as offenses mature
    total_base += week * 0.4
    total = round(total_base * 2) / 2
    total = max(28.0, min(total, 72.0))  # realistic bounds

    # O/U: if combined offensive rank > combined defensive rank → lean OVER
    ou = "OVER" if avg_off_rank > avg_def_rank + 3 else "UNDER"
    # Rivalry games tend to go UNDER (defensive effort, slower pace)
    if frozenset([away, home]) in RIVALRIES and total > 45:
        ou = "UNDER"

    # ── Projected scores ─────────────────────────────────────────────────
    ph = round(max(0, min(total, (total + raw_edge) / 2)))
    pa = round(total) - ph

    # ── Confidence scores — calibrated ranges ─────────────────────────────
    # mlC: moneyline confidence — correlates with SP+ gap + matchup clarity
    mlC = min(84, round(max(home_wp, away_wp) * 100))
    # spC: spread confidence — tighter than ML (more random)
    spC = min(65, max(44, int(52 + sp_gap * 0.75 + ats_edge * 4)))
    # ttC: total confidence — dependent on pace matchup clarity
    ttC = min(65, max(46, int(53 + abs(avg_off_rank - avg_def_rank) * 0.6 + pace_boost * 2)))

    # ── Market signals ───────────────────────────────────────────────────
    if sp_gap > 18:
        mv = "Sharp ↑"
    elif sp_gap > 10:
        mv = "Steam ↑"
    elif ats_edge > 0.04:
        mv = "Public →"
    elif sp_gap < 3:
        mv = "Neutral →"
    else:
        mv = "Value ↗"

    sp_p = min(88, max(35, int(42 + sp_gap * 1.4 + (mlC - 60) * 0.35)))

    # ── Analysis text ────────────────────────────────────────────────────
    fnm = home if home_fav else away
    dnm = away if home_fav else home
    rivalry_note = " Rivalry game — expect tighter margin." if frozenset([away,home]) in RIVALRIES else ""
    pace_note    = " High-pace matchup inflates total." if pace_boost >= 3.0 else ""

    if sp_gap > 22:
        txt = (f"{fnm} has a dominant SP+ edge (+{sp_gap:.1f} pts) over {dnm}. "
               f"Superior on both sides of ball — matchup ranks ({h_off} off / {h_def} def vs {a_off}/{a_def}). "
               f"Coaching advantage (+{abs(h_cch-a_cch)*100:.0f}%). Expect comfortable cover."+rivalry_note)
        pos = [f"{fnm} SP+ dominance", "Talent gap", "Coaching edge"]
        neg = [f"{dnm} upset potential", "Trap game risk"]
    elif sp_gap > 12:
        venue = "Neutral site — no HFA." if neutral else f"Home field adds ~2.8 pts for {home}."
        txt = (f"{fnm} SP+ edge of +{sp_gap:.1f} pts. {venue} "
               f"Matchup: {fnm} off-rank {h_off if home_fav else a_off} vs {dnm} def-rank {a_def if home_fav else h_def}. "
               f"ATS trend favors {fnm} ({int((h_ath if home_fav else a_ata)*100)}%)."+rivalry_note+pace_note)
        pos = [f"{fnm} SP+ edge", "ATS trend", "Coaching quality"]
        neg = ["Second-half letdown risk", "Cover variance"]
    elif sp_gap > 5:
        venue = "Neutral site." if neutral else "Home field is the tiebreaker."
        txt = (f"Competitive matchup — SP+ gap just {sp_gap:.1f} pts. {venue} "
               f"Lean {fnm} on matchup ({h_off if home_fav else a_off} off vs {a_def if home_fav else h_def} def). "
               f"Low conviction — monitor line movement."+rivalry_note+pace_note)
        pos = ["Slight SP+ lean", "Matchup edge"]
        neg = ["Low confidence", "Coin-flip territory", "Sharp two-way action"]
    else:
        txt = (f"Dead-even by SP+ ({a_sp:.1f} vs {h_sp:.1f}). "
               f"{'Neutral site removes HFA.' if neutral else f'Home field ({home}) is only edge.'} "
               f"Focus on total ({ou} {total}) rather than side — low side confidence."+rivalry_note+pace_note)
        pos = ["Total play preferred", "Pace analysis"]
        neg = ["Toss-up matchup", "No clear SP+ lean", "High variance"]

    return {"ml_away":ml_away,"ml_home":ml_home,
            "sp_away":sp if home_fav else -sp,
            "sp_home": -sp if home_fav else sp,
            "total":total,"ou":ou,"pa":pa,"ph":ph,
            "mlC":mlC,"spC":spC,"ttC":ttC,
            "txt":txt,"pos":pos,"neg":neg,
            "mv":mv,"sp_p":sp_p,"fa":not home_fav,
            "home_wp":home_wp,"away_wp":away_wp,"sp_gap":sp_gap}

def make_half_preds(away, home, p, week=0):
    """Half-game predictions based on full-game model output."""
    fa = p["fa"]; fnm = away if fa else home; dnm = home if fa else away
    sp_gap = p["sp_gap"]

    # 1st half: favorites cover at higher rate (game-plan execution)
    # ~47% of total points scored in 1H on average
    h1_share = 0.47 + (sp_gap / 500)   # big favorites score more in 1H
    h1t = round(p["total"] * h1_share * 2) / 2
    h2t = round((p["total"] - h1t) * 2) / 2

    # Spread: 1H spread ≈ 55% of full game; 2H ≈ 50%
    h1s = round(abs(p["sp_away"]) * 0.55 * 2) / 2
    h2s = round(abs(p["sp_away"]) * 0.50 * 2) / 2

    # 1H total: tends to go OVER (defenses wear in 2H)
    h1ou = "OVER" if p["ou"] == "OVER" else "UNDER"
    # 2H total: large favorites slow pace → UNDER more common
    h2ou = "UNDER" if sp_gap > 10 else ("OVER" if p["ou"] == "OVER" else "UNDER")

    # 2H winner: large favorites often win 2H even if dog covers 2H spread
    h2w = fnm if sp_gap > 7 else (home if fa else away)

    def hc(base, adj):
        return min(92, max(44, int(base + adj)))

    return {
        "h1_sp": h1s, "h1_sp_team": fnm, "h1_spC": hc(p["spC"], -3),
        "h1_total": h1t, "h1_ou": h1ou,   "h1_totC": hc(p["ttC"], -2),
        "h1_win": fnm,   "h1_winC": hc(p["mlC"], -4),
        "h2_sp": h2s, "h2_sp_team": fnm, "h2_spC": hc(p["spC"], -7),
        "h2_total": h2t, "h2_ou": h2ou,   "h2_totC": hc(p["ttC"], -5),
        "h2_win": h2w,   "h2_winC": hc(p["mlC"], -9),
        "fa": fa, "fnm": fnm
    }

def grade(c):
    if c < 0: return "PASS", "g-c"
    if c>=85: return "A+","g-ap"
    if c>=72: return "A","g-a"
    if c>=58: return "B","g-b"
    return "C","g-c"

def fml(v): return("+" if v>0 else "")+str(v)
def fsp(v): return("+" if v>0 else "")+str(v)
def rc_cls(ov):
    try: w,l=ov.split("-"); return "rec-w" if int(w)>int(l) else("rec-l" if int(l)>int(w) else "rec-e")
    except: return "rec-e"

# ── DAY / TIME GROUPING HELPERS ───────────────────────────────────────────
import re as _re2

def _parse_sort(t):
    """Sort key: day-offset (0-60000) + time in HHMM."""
    t2 = t.upper().replace("ET","").replace("EDT","").strip()
    day_off = 0
    for di, dn in enumerate(["MON","TUE","WED","THU","FRI","SAT","SUN"]):
        if t2.startswith(dn):
            day_off = di * 10000
            t2 = t2[3:].strip()
            break
    m = _re2.match(r"(\d+):(\d+)\s*(AM|PM)?", t2)
    if not m: return day_off + 9999
    h, mn = int(m.group(1)), int(m.group(2))
    period = m.group(3) or ("PM" if h < 7 else "AM")
    if period == "PM" and h != 12: h += 12
    if period == "AM" and h == 12: h = 0
    return day_off + h * 100 + mn

def _day_label(t):
    up = t.upper()
    for k,v in [("THU","Thursday"),("FRI","Friday"),("SAT","Saturday"),
                ("SUN","Sunday"),("MON","Monday"),("TUE","Tuesday"),("WED","Wednesday")]:
        if up.startswith(k): return v
    return "Saturday"

def _time_slot(t):
    s = _parse_sort(t) % 10000
    if s < 1130:  return "🌅 Morning  (before 11:30 AM)"
    if s < 1400:  return "☀️  Noon  (11:30 AM – 2:00 PM)"
    if s < 1700:  return "🌤  Afternoon  (2:00 PM – 5:00 PM)"
    if s < 1930:  return "🌆 Evening  (5:00 PM – 7:30 PM)"
    if s < 2130:  return "🌙 Prime Time  (7:30 PM – 9:30 PM)"
    return              "🌃 Late Night  (9:30 PM+)"


# ── COMPLETE 2026 SCHEDULE — ALL 4 DIVISIONS ──────────────────────────────
def G(a,h,t,tv,conf,venue,div="FBS",neutral=False):
    ar=str(AP_RANKS.get(a,"")) if AP_RANKS.get(a) else ""
    hr=str(AP_RANKS.get(h,"")) if AP_RANKS.get(h) else ""
    return{"away":a,"home":h,"time":t,"tv":tv,"conf":conf,"venue":venue,
           "div":div,"neutral":neutral,"away_rank":ar,"home_rank":hr,
           "away_rec":TEAM_RECORDS.get(a,""),
           "home_rec":TEAM_RECORDS.get(h,""),
           "away_score":"","home_score":"","status":"scheduled"}

# ── FBS ALL CONFERENCES ───────────────────────────────────────────────────
FBS_BY_CONF = {
    "SEC":["Alabama","Arkansas","Auburn","Florida","Georgia","Kentucky","LSU","Mississippi State",
           "Missouri","Oklahoma","Ole Miss","South Carolina","Tennessee","Texas","Texas A&M","Vanderbilt"],
    "Big Ten":["Illinois","Indiana","Iowa","Maryland","Michigan","Michigan State","Minnesota",
               "Nebraska","Northwestern","Ohio State","Oregon","Penn State","Purdue","Rutgers",
               "UCLA","USC","Washington","Wisconsin"],
    "ACC":["Boston College","California","Clemson","Duke","Florida State","Georgia Tech","Louisville",
           "Miami","NC State","North Carolina","Pitt","SMU","Stanford","Syracuse","Virginia",
           "Virginia Tech","Wake Forest"],
    "Big 12":["Arizona","Arizona State","Baylor","BYU","Cincinnati","Colorado","Houston","Iowa State",
              "Kansas","Kansas State","Oklahoma State","TCU","Texas Tech","UCF","Utah","West Virginia"],
    "Pac-12":["Boise State","Colorado State","Fresno State","Oregon State","San Diego State",
              "Texas State","Utah State","Washington State"],
    "Mountain West":["Air Force","Hawaii","Nevada","New Mexico","North Dakota State","Northern Illinois",
                     "San Jose State","UNLV","UTEP","Wyoming"],
    "AAC":["Army","Charlotte","East Carolina","Florida Atlantic","Memphis","Navy","North Texas",
           "Rice","Temple","Tulane","Tulsa","UAB","USF","UTSA"],
    "MAC":["Akron","Ball State","Bowling Green","Buffalo","Central Michigan","Eastern Michigan",
           "Kent State","Miami (OH)","Ohio","Sacramento State","Toledo","UMass","Western Michigan"],
    "Sun Belt":["Appalachian State","Arkansas State","Coastal Carolina","James Madison",
                "Georgia Southern","Georgia State","Louisiana","Louisiana Tech","Marshall",
                "Old Dominion","South Alabama","Southern Miss","Troy","ULM"],
    "CUSA":["Delaware","FIU","Jacksonville State","Kennesaw State","Liberty","Middle Tennessee",
            "Missouri State","New Mexico State","Sam Houston","WKU"],
    "Ind.":["Notre Dame","UConn"],
}

# ── SCHEDULE DATA ─────────────────────────────────────────────────────────
SCHEDULE = {
    0: [  # Week 0 — Aug 29
        # FBS
        G("North Carolina","TCU",        "12:00 PM","ESPN","Neutral","Aviva Stadium, Dublin Ireland",neutral=True),
        G("San Jose State","USC",         "3:00 PM","NBC","Big Ten","LA Memorial Coliseum, Los Angeles"),
        G("NC State","Virginia",          "3:30 PM","ESPN","ACC","Scott Stadium, Charlottesville VA"),
        G("Jacksonville St","North Dakota St","5:30 PM","CBSSN","MWC","Fargodome, Fargo ND"),
        G("Sacramento St","Eastern Michigan","6:30 PM","ESPN+","MAC","Rynearson Stadium, Ypsilanti MI"),
        G("Hawaii","Stanford",            "7:00 PM","ACCN","ACC","Stanford Stadium, Palo Alto CA"),
        G("New Mexico State","Florida State","7:00 PM","CW","ACC","Doak Campbell Stadium, Tallahassee FL"),
        G("Memphis","UNLV",               "10:00 PM","FOX","MWC","Allegiant Stadium, Las Vegas NV"),
        # FCS
        G("Robert Morris","Wagner",       "12:00 PM","ESPN+","NEC","Wagner College, Staten Island NY","FCS"),
        G("Central Connecticut","South Dakota","2:00 PM","ESPN+","MVFC","DakotaDome, Vermillion SD","FCS"),
        G("Alabama State","Southern",     "3:00 PM","ESPNU","SWAC","Legion Field, Birmingham AL","FCS",True),
        G("UC Davis","Portland State",    "3:00 PM","ESPN+","Big Sky","Viking Stadium, Portland OR","FCS"),
        G("Lehigh","Holy Cross",          "3:30 PM","ESPN+","Patriot","Hart Center, Worcester MA","FCS"),
        G("Eastern Washington","Northern Arizona","5:00 PM","ESPN+","Big Sky","Walkup Skydome, Flagstaff AZ","FCS"),
        G("Campbell","East Tennessee St", "5:30 PM","ESPN+","SoCon","William B. Greene Stadium, Johnson City TN","FCS"),
        G("SE Missouri State","Indiana State","6:00 PM","ESPN+","MVFC","Memorial Stadium, Terre Haute IN","FCS"),
        G("Bucknell","Richmond",          "6:00 PM","ESPN+","Patriot","Robins Stadium, Richmond VA","FCS"),
        G("VMI","Idaho State",            "6:00 PM","ESPN+","Big Sky","Holt Arena, Pocatello ID","FCS"),
        G("The Citadel","Wofford",        "6:00 PM","ESPN+","SoCon","Gibbs Stadium, Spartanburg SC","FCS"),
        G("East Texas A&M","Mercer",      "7:00 PM","ESPN","SoCon","Five Star Stadium, Macon GA","FCS"),
        G("Monmouth","Tennessee Tech",    "7:00 PM","ESPN+","SoCon","Tucker Stadium, Cookeville TN","FCS"),
        G("Abilene Christian","Lamar",    "7:00 PM","ESPN+","Southland","Provost Umphrey Stadium, Beaumont TX","FCS"),
        G("Eastern Kentucky","Western Carolina","7:00 PM","ESPN+","SoCon","E.J. Whitmire Stadium, Cullowhee NC","FCS"),
        G("Stephen F. Austin","McNeese",  "7:00 PM","ESPN+","Southland","Cowboy Stadium, Lake Charles LA","FCS"),
        G("Howard","Alabama A&M",         "7:30 PM","ABC","MEAC/SWAC","Center Parc Stadium, Atlanta GA","FCS",True),
        G("Jackson State","Tennessee State","8:30 PM","ESPN+","SWAC","Nissan Stadium, Nashville TN","FCS"),
        G("Prairie View A&M","Tarleton State","9:00 PM","ESPN2","UAC","Memorial Stadium, Stephenville TX","FCS"),
        G("Southern Utah","Montana",      "9:00 PM","ESPN+","Big Sky","Washington-Grizzly Stadium, Missoula MT","FCS"),
        G("Montana State","Utah Tech",    "10:00 PM","ESPN+","Big Sky","Burns Arena, St. George UT","FCS"),
        # D-II
        G("Ferris State","Findlay",       "1:00 PM","ESPN+","GLIAC","Donnell Stadium, Findlay OH","D-II"),
        G("Delta State","West Alabama",   "2:00 PM","—","GSC","UWA Foley Stadium, Livingston AL","D-II"),
        G("Colorado Mesa","Western State","2:00 PM","—","RMAC","Mountaineer Bowl, Gunnison CO","D-II"),
        G("Shepherd","Glenville State",   "1:00 PM","—","MEC","Pioneer Bowl, Glenville WV","D-II"),
        G("Minnesota Duluth","Bemidji St","2:00 PM","—","NSIC","Chet Anderson Stadium, Bemidji MN","D-II"),
        # D-III
        G("Mount Union","Ohio Northern",  "1:00 PM","—","OAC","Dial-Roberson Stadium, Ada OH","D-III"),
        G("North Central","Wheaton IL",   "1:00 PM","—","CCIW","Anderson Athletic Complex, Wheaton IL","D-III"),
        G("Mary Hardin-Baylor","Hardin-Simmons","2:00 PM","—","ASC","Elbert Goldsby Stadium, Abilene TX","D-III"),
        G("Linfield","Pacific Lutheran",  "4:00 PM","—","NWC","Sparks Stadium, Parkland WA","D-III"),
        G("St. John's MN","Bethel MN",    "1:00 PM","—","MIAC","Bethel Stadium, St. Paul MN","D-III"),
        G("Wisconsin-Whitewater","UW-Oshkosh","1:00 PM","—","WIAC","J.J. Keller Field, Oshkosh WI","D-III"),
    ],
    1: [  # Week 1 — Sep 3-7
        G("UMass","Rutgers",              "6:00 PM","BTN","Big Ten","SHI Stadium, Piscataway NJ"),
        G("Colorado","Georgia Tech",      "8:00 PM","ESPN","ACC","Bobby Dodd Stadium, Atlanta GA"),
        G("Akron","Wake Forest",          "7:00 PM","ACCN","ACC","Truist Field, Winston-Salem NC"),
        G("UAB","Illinois",               "9:00 PM","BTN","Big Ten","Memorial Stadium, Champaign IL"),
        G("Fresno State","USC",           "9:00 PM","FOX","Big Ten","LA Memorial Coliseum, Los Angeles CA"),
        G("Miami","Stanford",             "9:00 PM","ESPN","ACC","Stanford Stadium, Palo Alto CA"),
        G("East Carolina","Alabama",      "12:00 PM","ABC","SEC","Bryant-Denny Stadium, Tuscaloosa AL"),
        G("Ball State","Ohio State",      "12:30 PM","BTN","Big Ten","Ohio Stadium, Columbus OH"),
        G("North Texas","Indiana",        "12:00 PM","FOX","Big Ten","Memorial Stadium, Bloomington IN"),
        G("Baylor","Auburn",              "3:30 PM","ABC","SEC","Jordan-Hare Stadium, Auburn AL"),
        G("Boise State","Oregon",         "3:30 PM","CBS","Big Ten","Autzen Stadium, Eugene OR"),
        G("Texas State","Texas",          "3:30 PM","ESPN","SEC","Darrell K Royal Stadium, Austin TX"),
        G("Tulane","Duke",                "3:30 PM","ESPN2","ACC","Wallace Wade Stadium, Durham NC"),
        G("Oklahoma State","Tulsa",       "3:45 PM","ESPNU","AAC","H.A. Chapman Stadium, Tulsa OK"),
        G("Clemson","LSU",                "7:30 PM","ABC","SEC","Tiger Stadium (Death Valley), Baton Rouge LA"),
        G("W. Michigan","Michigan",       "7:30 PM","NBC","Big Ten","Michigan Stadium (The Big House)"),
        G("Florida Atlantic","Florida",   "7:45 PM","SEC+","SEC","Ben Hill Griffin Stadium (The Swamp)"),
        G("Wisconsin","Notre Dame",       "7:30 PM","NBC","Neutral","Lambeau Field, Green Bay WI",True),
        G("Louisville","Ole Miss",        "7:30 PM","ABC","Neutral","FirstBank Stadium, Nashville TN",True),
        G("SMU","Florida State",          "7:30 PM","ESPN","ACC","Doak Campbell Stadium, Tallahassee FL"),
        G("FIU","South Florida",          "7:00 PM","ESPN+","AAC","Raymond James Stadium, Tampa FL"),
        G("UCLA","California",            "10:30 PM","ESPN","ACC","California Memorial Stadium, Berkeley CA"),
        G("Washington St","Washington",   "10:30 PM","FS1","Big Ten","Husky Stadium, Seattle WA"),
        # FCS Week 1
        G("Bethune-Cookman","UCF",        "7:00 PM","ESPN+","AAC","FBC Mortgage Stadium, Orlando FL","FCS"),
        G("Idaho","Utah",                 "9:00 PM","ESPNU","Big 12","Rice-Eccles Stadium, Salt Lake City UT","FCS"),
        G("Indiana State","Purdue",       "7:00 PM","BTN","Big Ten","Ross-Ade Stadium, West Lafayette IN","FCS"),
        G("Southern Illinois","Samford",  "6:00 PM","ESPN+","SoCon","Seibert Stadium, Birmingham AL","FCS"),
        G("Morgan State","Hampton",       "1:00 PM","MEAC+","MEAC","Hampton Stadium","FCS"),
        G("Villanova","Louisville",       "7:00 PM","ACCN","ACC","L&N Federal Credit Union Stadium","FCS"),
        G("NC A&T","Georgia State",       "7:00 PM","ESPN+","Sun Belt","Center Parc Stadium, Atlanta GA","FCS"),
        G("LIU","Kansas",                 "8:00 PM","ESPNU","Big 12","David Booth Kansas Memorial Stadium","FCS"),
        G("Tennessee State","Georgia",    "3:00 PM","SEC+","SEC","Sanford Stadium, Athens GA","FCS"),
        # D-II Week 1
        G("Tarleton State","TAMU-Commerce","7:00 PM","—","Lone Star","Memorial Stadium, Stephenville TX","D-II"),
        G("Minnesota Duluth","Augsburg",  "1:00 PM","—","NSIC","Griggs Stadium, Minneapolis MN","D-II"),
        G("Washburn","Emporia State",     "2:00 PM","—","MIAA","Welch Stadium, Emporia KS","D-II"),
        # D-III Week 1
        G("Amherst","Williams",           "1:00 PM","—","NESCAC","Weston Field, Williamstown MA","D-III"),
        G("Muhlenberg","Johns Hopkins",   "1:00 PM","—","Centennial","Homewood Field, Baltimore MD","D-III"),
        G("Hope","Calvin",                "1:30 PM","—","MIAA","Calvin University, Grand Rapids MI","D-III"),
        G("Wartburg","Buena Vista",       "1:00 PM","—","Iowa Conf.","Strandberg Memorial Stadium, Storm Lake IA","D-III"),
    ],
    2: [  # Week 2 — Sep 10-13, 2026 — SOURCE: fbschedules.com (verified)
        # ── THURSDAY Sep 10 ──────────────────────────────────────────────
        G("Florida A&M","Miami",                "Thu 8:00 PM","ACCN",   "ACC",      "Hard Rock Stadium, Miami Gardens FL"),
        # ── FRIDAY Sep 11 ────────────────────────────────────────────────
        G("Villanova","Louisville",             "Fri 7:00 PM","ACCN",   "ACC",      "L&N Federal Credit Union Stadium, Louisville KY","FCS"),
        G("Norfolk State","Virginia",           "Fri 7:00 PM","ACCNX",  "ACC",      "Scott Stadium, Charlottesville VA","FCS"),
        G("Richmond","NC State",                "Fri 7:00 PM","ESPNU",  "ACC",      "Carter-Finley Stadium, Raleigh NC","FCS"),
        G("Rutgers","Boston College",           "Fri 7:30 PM","ESPN2",  "ACC",      "Alumni Stadium, Chestnut Hill MA"),
        G("Missouri","Kansas",                  "Fri 8:00 PM","FOX",    "Big 12",   "David Booth Kansas Memorial Stadium, Lawrence KS"),
        # ── SATURDAY Sep 12 — 12:00 PM ───────────────────────────────────
        G("Oregon","Oklahoma State",            "Sat 12:00 PM","ESPN",  "Big 12",   "Boone Pickens Stadium, Stillwater OK"),
        G("Arizona State","Texas A&M",          "Sat 12:00 PM","ABC",   "SEC",      "Kyle Field, College Station TX"),
        G("Oklahoma","Michigan",                "Sat 12:00 PM","FOX",   "Big Ten",  "Michigan Stadium, Ann Arbor MI"),
        G("Penn State","Temple",                "Sat 12:00 PM","ESPN2", "AAC",      "Lincoln Financial Field, Philadelphia PA"),
        G("Washington State","Kansas State",    "Sat 12:00 PM","TNT",   "Big 12",   "Bill Snyder Family Stadium, Manhattan KS"),
        G("ETSU","North Carolina",              "Sat 12:00 PM","ACCN",  "ACC",      "Kenan Memorial Stadium, Chapel Hill NC","FCS"),
        G("Old Dominion","Virginia Tech",       "Sat 12:00 PM","CW",    "ACC",      "Lane Stadium, Blacksburg VA"),
        G("Wake Forest","Purdue",               "Sat 12:00 PM","FS1",   "Big Ten",  "Ross-Ade Stadium, West Lafayette IN"),
        G("South Florida","Army",               "Sat 12:00 PM","CBSSN", "AAC",      "Michie Stadium, West Point NY"),
        G("Howard","Indiana",                   "Sat 12:00 PM","BTN",   "Big Ten",  "Memorial Stadium, Bloomington IN","FCS"),
        G("App State","East Carolina",          "Sat 12:00 PM","ESPNU", "AAC",      "Dowdy-Ficklen Stadium, Greenville NC"),
        G("Gardner-Webb","Liberty",             "Sat 12:00 PM","ESPN+", "CUSA",     "Williams Stadium, Lynchburg VA","FCS"),
        G("Wofford","Kent State",               "Sat 12:00 PM","ESPN+", "MAC",      "Dix Stadium, Kent OH","FCS"),
        G("EMU","Michigan State",               "Sat 12:00 PM","BTN",   "Big Ten",  "Spartan Stadium, East Lansing MI"),
        G("Maryland","UConn",                   "Sat 12:00 PM","CBSSN", "AAC",      "Rentschler Field, East Hartford CT"),
        G("Mississippi State","Minnesota",      "Sat 12:00 PM","CBS",   "Big Ten",  "Huntington Bank Stadium, Minneapolis MN"),
        G("Utah State","Washington",            "Sat 12:00 PM","BTN",   "Big Ten",  "Husky Stadium, Seattle WA"),
        # ── SATURDAY Sep 12 — 12:45 PM ───────────────────────────────────
        G("Western Kentucky","Georgia",         "Sat 12:45 PM","SECN+", "SEC",      "Sanford Stadium, Athens GA","FCS"),
        G("Colgate","Central Michigan",         "Sat 1:00 PM","ESPN+",  "MAC",      "Kelly/Shorts Stadium, Mt. Pleasant MI","FCS"),
        G("Holy Cross","Miami OH",              "Sat 1:00 PM","ESPN+",  "MAC",      "Yager Stadium, Oxford OH","FCS"),
        G("UT Martin","West Virginia",          "Sat 1:00 PM","ESPN+",  "Big 12",   "Milan Puskar Stadium, Morgantown WV","FCS"),
        # ── SATURDAY Sep 12 — 2:00 PM ────────────────────────────────────
        G("Stony Brook","Ball State",           "Sat 2:00 PM","ESPN+",  "MAC",      "Scheumann Stadium, Muncie IN","FCS"),
        # ── SATURDAY Sep 12 — 3:30 PM ────────────────────────────────────
        G("Alabama","Kentucky",                 "Sat 3:30 PM","ABC",    "SEC",      "Kroger Field, Lexington KY"),
        G("Arizona","BYU",                      "Sat 3:30 PM","FOX",    "Big 12",   "LaVell Edwards Stadium, Provo UT"),
        G("Duke","Illinois",                    "Sat 3:30 PM","FS1",    "Big Ten",  "Memorial Stadium, Champaign IL"),
        G("UCF","Pittsburgh",                   "Sat 3:30 PM","ESPN2",  "ACC",      "Acrisure Stadium, Pittsburgh PA"),
        G("California","Syracuse",              "Sat 3:30 PM","ACCN",   "ACC",      "JMA Wireless Dome, Syracuse NY"),
        G("Robert Morris","Akron",              "Sat 3:30 PM","ESPN+",  "MAC",      "InfoCision Stadium, Akron OH","FCS"),
        G("Sacred Heart","UMass",               "Sat 3:30 PM","ESPN+",  "MAC",      "Warren McGuirk Alumni Stadium, Amherst MA","FCS"),
        G("CCSU","Toledo",                      "Sat 3:30 PM","ESPN+",  "MAC",      "Glass Bowl, Toledo OH","FCS"),
        G("Weber State","Colorado",             "Sat 3:30 PM","ESPN+",  "Big 12",   "Folsom Field, Boulder CO","FCS"),
        G("ULM","UAB",                          "Sat 3:30 PM","ESPN+",  "Sun Belt", "Protective Stadium, Birmingham AL"),
        G("UTSA","Texas State",                 "Sat 3:30 PM","CW",     "CUSA",     "Bobcat Stadium, San Marcos TX"),
        G("Rice","Notre Dame",                  "Sat 3:30 PM","NBC",    "Ind.",     "Notre Dame Stadium, South Bend IN"),
        G("UNLV","North Texas",                 "Sat 3:45 PM","ESPNU",  "AAC",      "DATCU Stadium, Denton TX"),
        # ── SATURDAY Sep 12 — 4:00 PM ────────────────────────────────────
        G("UC Davis","SMU",                     "Sat 4:00 PM","ACCNX",  "ACC",      "Gerald J. Ford Stadium, Dallas TX","FCS"),
        G("Alabama State","Troy",               "Sat 4:00 PM","ESPN+",  "Sun Belt", "Veterans Memorial Stadium, Troy AL","FCS"),
        G("Northern Colorado","Wyoming",        "Sat 4:00 PM","MW+",    "MWC",      "War Memorial Stadium, Laramie WY","FCS"),
        G("Mercyhurst","New Mexico",            "Sat 4:00 PM","MW+",    "MWC",      "University Stadium, Albuquerque NM","FCS"),
        G("Delaware","Vanderbilt",              "Sat 4:15 PM","SECN+",  "SEC",      "FirstBank Stadium, Nashville TN","FCS"),
        # ── SATURDAY Sep 12 — 5:30 PM ────────────────────────────────────
        G("Campbell","Florida",                 "Sat 5:30 PM","SECN+",  "SEC",      "Ben Hill Griffin Stadium, Gainesville FL","FCS"),
        # ── SATURDAY Sep 12 — 6:00 PM ────────────────────────────────────
        G("Memphis","Boise State",              "Sat 6:00 PM","USA",    "Pac-12",   "Albertsons Stadium, Boise ID"),
        G("Buffalo","FIU",                      "Sat 6:00 PM","ESPN+",  "MAC",      "FIU Stadium, Miami FL"),
        G("Jacksonville State","Ohio",          "Sat 6:00 PM","ESPN+",  "MAC",      "Peden Stadium, Athens OH"),
        G("Monmouth","Western Michigan",        "Sat 6:30 PM","ESPN+",  "MAC",      "Waldo Stadium, Kalamazoo MI","FCS"),
        # ── SATURDAY Sep 12 — 7:00 PM ────────────────────────────────────
        G("Tennessee","Georgia Tech",           "Sat 7:00 PM","ESPN",   "ACC",      "Bobby Dodd Stadium, Atlanta GA"),
        G("South Alabama","Tulane",             "Sat 7:00 PM","ESPN+",  "AAC",      "Yulman Stadium, New Orleans LA"),
        G("Tulsa","Sam Houston State",          "Sat 7:00 PM","ESPN+",  "AAC",      "Bowers Stadium, Huntsville TX"),
        G("MTSU","Marshall",                    "Sat 7:00 PM","ESPN+",  "Sun Belt", "Joan C. Edwards Stadium, Huntington WV"),
        G("West Georgia","Arkansas State",      "Sat 7:00 PM","ESPN+",  "Sun Belt", "Centennial Bank Stadium, Jonesboro AR","FCS"),
        G("Georgia State","Kennesaw State",     "Sat 7:00 PM","ESPN+",  "CUSA",     "Fifth Third Stadium, Kennesaw GA"),
        G("Lindenwood","Missouri State",        "Sat 7:00 PM","ESPN+",  "CUSA",     "Plaster Field, Springfield MO","FCS"),
        G("Towson","South Carolina",            "Sat 7:00 PM","SECN+",  "SEC",      "Williams-Brice Stadium, Columbia SC","FCS"),
        G("Bowling Green","Nebraska",           "Sat 7:00 PM","FS1",    "Big Ten",  "Memorial Stadium, Lincoln NE"),
        G("Illinois State","Northern Illinois", "Sat 7:00 PM","MW+",    "MWC",      "Huskie Stadium, DeKalb IL","FCS"),
        G("Southern Utah","Colorado State",     "Sat 7:00 PM","CBSSN",  "Pac-12",   "Canvas Stadium, Fort Collins CO","FCS"),
        G("Western Carolina","Cincinnati",      "Sat 7:00 PM","ESPN+",  "Big 12",   "Nippert Stadium, Cincinnati OH","FCS"),
        G("Southern","Houston",                 "Sat 7:00 PM","ESPN+",  "Big 12",   "TDECU Stadium, Houston TX","FCS"),
        # ── SATURDAY Sep 12 — 7:15 PM ────────────────────────────────────
        G("San Diego State","UCLA",             "Sat 7:15 PM","BTN",    "Big Ten",  "Rose Bowl, Pasadena CA"),
        G("Western Illinois","Wisconsin",       "Sat 7:15 PM","BTN",    "Big Ten",  "Camp Randall Stadium, Madison WI","FCS"),
        # ── SATURDAY Sep 12 — 7:30 PM ────────────────────────────────────
        G("Ohio State","Texas",                 "Sat 7:30 PM","ABC",    "SEC",      "Darrell K Royal Stadium, Austin TX"),
        G("Iowa State","Iowa",                  "Sat 7:30 PM","NBC",    "Big Ten",  "Kinnick Stadium, Iowa City IA"),
        G("Texas Tech","Oregon State",          "Sat 7:30 PM","CBS",    "Pac-12",   "Reser Stadium, Corvallis OR"),
        G("Georgia Southern","Clemson",         "Sat 7:30 PM","ACCN",   "ACC",      "Memorial Stadium, Clemson SC"),
        G("Louisiana Tech","LSU",               "Sat 7:30 PM","SECN+",  "SEC",      "Tiger Stadium, Baton Rouge LA"),
        G("Fordham","Coastal Carolina",         "Sat 7:30 PM","ESPN+",  "Sun Belt", "Brooks Stadium, Conway SC","FCS"),
        G("Grambling State","TCU",              "Sat 8:00 PM","ESPN+",  "Big 12",   "Amon G. Carter Stadium, Fort Worth TX","FCS"),
        G("Prairie View A&M","Baylor",          "Sat 8:00 PM","ESPN+",  "Big 12",   "McLane Stadium, Waco TX","FCS"),
        # ── SATURDAY Sep 12 — 7:45 PM ────────────────────────────────────
        G("Navy","Florida Atlantic",            "Sat 7:45 PM","ESPNU",  "AAC",      "FAU Stadium, Boca Raton FL"),
        G("Charlotte","Ole Miss",               "Sat 7:45 PM","ESPN2",  "SEC",      "Vaught-Hemingway Stadium, Oxford MS"),
        G("Southern Miss","Auburn",             "Sat 7:45 PM","SECN",   "SEC",      "Jordan-Hare Stadium, Auburn AL"),
        # ── SATURDAY Sep 12 — Late Night ─────────────────────────────────
        G("North Dakota State","Air Force",     "Sat 10:00 PM","FS1",   "MWC",      "Falcon Stadium, Colorado Springs CO"),
        G("Cal Poly","San Jose State",          "Sat 9:00 PM","NBCS",   "MWC",      "CEFCU Stadium, San Jose CA","FCS"),
        G("Texas Southern","UTEP",              "Sat 9:00 PM","MW+",    "MWC",      "Sun Bowl, El Paso TX","FCS"),
        G("Arkansas","Utah",                    "Sat 10:15 PM","ESPN",  "Big 12",   "Rice-Eccles Stadium, Salt Lake City UT"),
        G("Sacramento State","Fresno State",    "Sat 10:30 PM","CBSSN", "Pac-12",   "Bulldog Stadium, Fresno CA"),
        G("Montana State","Nevada",             "Sat 10:30 PM","CW",    "MWC",      "Mackay Stadium, Reno NV","FCS"),
        G("Louisiana","USC",                    "Sat 11:00 PM","BTN",   "Big Ten",  "LA Memorial Coliseum, Los Angeles CA"),
        G("New Mexico State","Hawaii",          "Sun 12:00 AM","MW+",   "MWC",      "Clarence T.C. Ching Complex, Honolulu HI"),
        # ── D-II ─────────────────────────────────────────────────────────
        G("Ferris State","Lake Erie",           "Sat 1:00 PM","—",      "GLIAC",    "Albert C. Baumgartner Stadium, Painesville OH","D-II"),
        G("Delta State","Shorter",              "Sat 2:00 PM","—",      "GSC",      "Barron Stadium, Rome GA","D-II"),
        G("Colorado Mesa","Fort Lewis",         "Sat 2:00 PM","—",      "RMAC",     "Miller Activity Center, Durango CO","D-II"),
        G("Tarleton State","Midwestern State",  "Sat 7:00 PM","—",      "Lone Star", "Memorial Stadium, Stephenville TX","D-II"),
        G("Minnesota Duluth","Concordia-St Paul","Sat 1:00 PM","—",     "NSIC",     "Malosky Stadium, Duluth MN","D-II"),
        # ── D-III ────────────────────────────────────────────────────────
        G("Mount Union","Ohio Wesleyan",        "Sat 1:00 PM","—",      "OAC",      "Phillips-Perkins Field, Delaware OH","D-III"),
        G("North Central","Millikin",           "Sat 1:00 PM","—",      "CCIW",     "Harold V. Spear Stadium, Decatur IL","D-III"),
        G("Wisconsin-Whitewater","UW-Platteville","Sat 1:00 PM","—",    "WIAC",     "Lillo Field, Platteville WI","D-III"),
        G("Mary Hardin-Baylor","Sul Ross State","Sat 2:00 PM","—",      "ASC",      "Bulldog Bowl, Alpine TX","D-III"),
        G("Amherst","Tufts",                    "Sat 1:00 PM","—",      "NESCAC",   "Carol Zicklin Field, Medford MA","D-III"),
    ],
    3: [  # Week 3 — Sep 17-19, 2026 — COMPLETE ALL DIVISIONS
        # ── THURSDAY Sep 17 ──────────────────────────────────────────────
        G("Syracuse","Pittsburgh",               "Thu 7:30 PM","ESPN",   "ACC",       "Acrisure Stadium, Pittsburgh PA"),
        # ── FRIDAY Sep 18 ────────────────────────────────────────────────
        G("Miami","Wake Forest",                 "Fri 7:30 PM","ESPN",   "ACC",       "Truist Field, Winston-Salem NC"),
        G("Houston","Texas Tech",                "Fri 8:00 PM","FOX",    "Big 12",    "Jones AT&T Stadium, Lubbock TX"),
        G("Portland State","Oregon",             "Fri 10:30 PM","BTN",   "Big Ten",   "Autzen Stadium, Eugene OR","FCS"),
        # ── SATURDAY Sep 19 — 11:30 AM ───────────────────────────────────
        G("Coastal Carolina","Delaware",         "Sat 11:30 AM","CBSSN", "Sun Belt",  "Delaware Stadium, Newark DE"),
        # ── SATURDAY Sep 19 — 12:00 PM — FBS ────────────────────────────
        G("Georgia","Arkansas",                  "Sat 12:00 PM","ABC",   "SEC",       "Donald W. Reynolds Razorback Stadium, Fayetteville AR"),
        G("Kent State","Ohio State",             "Sat 12:00 PM","FOX",   "Big Ten",   "Ohio Stadium, Columbus OH"),
        G("Buffalo","Penn State",                "Sat 12:00 PM","BTN",   "Big Ten",   "Beaver Stadium, State College PA"),
        G("Tulane","Kansas State",               "Sat 12:00 PM","ESPN2", "Big 12",    "Bill Snyder Family Stadium, Manhattan KS"),
        G("Bowling Green","Iowa State",          "Sat 12:00 PM","ESPNU", "Big 12",    "Jack Trice Stadium, Ames IA"),
        G("Arizona State","Kansas",              "Sat 12:00 PM","FS1",   "Big 12",    "Wembley Stadium, London England",neutral=True),
        G("Mercer","Georgia Tech",               "Sat 12:00 PM","ACCN",  "ACC",       "Bobby Dodd Stadium, Atlanta GA","FCS"),
        G("North Carolina","Clemson",            "Sat 12:00 PM","ESPN",  "ACC",       "Memorial Stadium, Clemson SC"),
        G("Akron","Minnesota",                   "Sat 12:00 PM","BTN",   "Big Ten",   "Huntington Bank Stadium, Minneapolis MN"),
        G("North Texas","Texas State",           "Sat 12:00 PM","USA",   "AAC",       "Bobcat Stadium, San Marcos TX"),
        G("EMU","Wisconsin",                     "Sat 12:30 PM","Peacock","Big Ten",  "Camp Randall Stadium, Madison WI"),
        G("NC State","Vanderbilt",               "Sat 12:45 PM","SECN+", "SEC",       "FirstBank Stadium, Nashville TN"),
        G("Wyoming","Central Michigan",          "Sat 1:00 PM","ESPN+",  "MAC",       "Kelly/Shorts Stadium, Mt. Pleasant MI"),
        # ── FCS 12:00-1:00 PM ────────────────────────────────────────────
        G("Richmond","Stony Brook",              "Sat 12:00 PM","FloSports","CAA",    "Kenneth P. LaValle Stadium, Stony Brook NY","FCS"),
        G("Villanova","Towson",                  "Sat 12:00 PM","FloSports","CAA",    "Johnny Unitas Stadium, Towson MD","FCS"),
        G("New Hampshire","Elon",                "Sat 12:00 PM","FloSports","CAA",    "Rhodes Stadium, Elon NC","FCS"),
        G("UAlbany","Maine",                     "Sat 12:00 PM","FloSports","CAA",    "Harold Alfond Sports Stadium, Orono ME","FCS"),
        G("Samford","Furman",                    "Sat 12:00 PM","ESPN+", "SoCon",     "Paladin Stadium, Greenville SC","FCS"),
        G("Holy Cross","Lehigh",                 "Sat 12:00 PM","ESPN+", "Patriot",   "Goodman Stadium, Bethlehem PA","FCS"),
        G("Fordham","Georgetown",                "Sat 12:00 PM","ESPN+", "Patriot",   "Cooper Field, Washington DC","FCS"),
        G("Alabama State","Grambling State",     "Sat 12:00 PM","SWAC TV","SWAC",     "Eddie G. Robinson Memorial Stadium, Grambling LA","FCS"),
        G("North Carolina A&T","Howard",         "Sat 12:00 PM","ESPN+", "MEAC",      "Greene Stadium, Washington DC","FCS"),
        G("Morgan State","Delaware State",       "Sat 12:00 PM","MEAC+", "MEAC",      "Alumni Stadium, Dover DE","FCS"),
        G("Drake","Dayton",                      "Sat 12:00 PM","ESPN+", "Pioneer",   "Welcome Stadium, Dayton OH","FCS"),
        G("St. Thomas","Morehead State",         "Sat 12:00 PM","ESPN+", "Pioneer",   "O'Shaughnessy Stadium, Saint Paul MN","FCS"),
        G("Stonehill","LIU",                     "Sat 12:00 PM","NEC+",  "NEC",       "Shark Stadium, Brookville NY","FCS"),
        G("Duquesne","Robert Morris",            "Sat 12:00 PM","ESPN+", "NEC",       "Joe Walton Stadium, Moon Township PA","FCS"),
        G("New Haven","Merrimack",               "Sat 12:00 PM","NEC+",  "NEC",       "Duane Stadium, North Andover MA","FCS"),
        G("Utah Tech","Northern Arizona",        "Sat 12:00 PM","ESPN+", "Big Sky",   "J. Lawrence Walkup Skydome, Flagstaff AZ","FCS"),
        G("Cornell","Columbia",                  "Sat 1:00 PM","ESPN+",  "Ivy",       "Robert K. Kraft Field, New York NY","FCS"),
        G("Yale","Dartmouth",                    "Sat 1:00 PM","ESPN+",  "Ivy",       "Memorial Field, Hanover NH","FCS"),
        G("Harvard","Brown",                     "Sat 1:00 PM","ESPN+",  "Ivy",       "Brown Stadium, Providence RI","FCS"),
        G("Princeton","Penn",                    "Sat 1:00 PM","ESPN+",  "Ivy",       "Franklin Field, Philadelphia PA","FCS"),
        G("Northern Colorado","Montana",         "Sat 1:00 PM","ESPN+",  "Big Sky",   "Washington-Grizzly Stadium, Missoula MT","FCS"),
        G("Idaho","Eastern Washington",          "Sat 1:00 PM","ESPN+",  "Big Sky",   "Roos Field, Cheney WA","FCS"),
        G("Hampton","Delaware",                  "Sat 1:00 PM","ESPN+",  "CAA",       "Delaware Stadium, Newark DE","FCS"),
        G("Mercer","Western Carolina",           "Sat 1:00 PM","ESPN+",  "SoCon",     "E.J. Whitmire Stadium, Cullowhee NC","FCS"),
        G("Tennessee Tech","VMI",                "Sat 1:00 PM","ESPN+",  "SoCon",     "Foster Stadium, Lexington VA","FCS"),
        G("Colgate","Bucknell",                  "Sat 1:00 PM","ESPN+",  "Patriot",   "Christy Mathewson-Memorial Stadium, Lewisburg PA","FCS"),
        G("Lafayette","Villanova",               "Sat 1:00 PM","ESPN+",  "Patriot",   "Fisher Stadium, Easton PA","FCS"),
        G("Austin Peay","Eastern Illinois",      "Sat 1:00 PM","ESPN+",  "OVC",       "O'Brien Field, Charleston IL","FCS"),
        G("Valparaiso","Butler",                 "Sat 1:00 PM","ESPN+",  "Pioneer",   "Sellick Bowl, Indianapolis IN","FCS"),
        G("Stetson","Marist",                    "Sat 1:00 PM","ESPN+",  "Pioneer",   "Tenney Stadium, Poughkeepsie NY","FCS"),
        G("Wagner","Central Connecticut",        "Sat 1:00 PM","ESPN+",  "NEC",       "Hameline Field, Staten Island NY","FCS"),
        # ── SATURDAY Sep 19 — 2:00 PM — FBS ─────────────────────────────
        G("Maine","Boston College",              "Sat 2:00 PM","ACCNX",  "ACC",       "Alumni Stadium, Chestnut Hill MA","FCS"),
        G("Southern Illinois","Illinois",        "Sat 2:00 PM","Peacock","Big Ten",   "Memorial Stadium, Champaign IL","FCS"),
        # ── FCS 2:00 PM ──────────────────────────────────────────────────
        G("UC Davis","Idaho State",              "Sat 2:00 PM","ESPN+",  "Big Sky",   "ICCU Dome, Pocatello ID","FCS"),
        G("Cal Poly","Weber State",              "Sat 2:00 PM","ESPN+",  "Big Sky",   "Stewart Stadium, Ogden UT","FCS"),
        G("Montana State","Southern Utah",       "Sat 2:00 PM","ESPN+",  "Big Sky",   "Bobcat Stadium, Bozeman MT","FCS"),
        G("South Dakota State","South Dakota",   "Sat 2:00 PM","ESPN+",  "MVFC",      "DakotaDome, Vermillion SD","FCS"),
        G("Southern Illinois","Indiana State",   "Sat 2:00 PM","ESPN+",  "MVFC",      "Memorial Stadium, Terre Haute IN","FCS"),
        G("Northern Iowa","Illinois State",      "Sat 2:00 PM","ESPN+",  "MVFC",      "Hancock Stadium, Normal IL","FCS"),
        G("Youngstown State","North Dakota",     "Sat 2:00 PM","ESPN+",  "MVFC",      "Alerus Center, Grand Forks ND","FCS"),
        G("Chattanooga","ETSU",                  "Sat 2:00 PM","ESPN+",  "SoCon",     "William B. Greene Jr. Stadium, Johnson City TN","FCS"),
        G("Wofford","The Citadel",               "Sat 2:00 PM","ESPN+",  "SoCon",     "Johnson Hagood Stadium, Charleston SC","FCS"),
        G("Campbell","Monmouth",                 "Sat 2:00 PM","FloSports","CAA",     "Kessler Stadium, West Long Branch NJ","FCS"),
        G("McNeese","Abilene Christian",         "Sat 2:00 PM","ESPN+",  "Southland", "Anthony Field, Abilene TX","FCS"),
        G("Houston Christian","Lamar",           "Sat 2:00 PM","ESPN+",  "Southland", "Provost Umphrey Stadium, Beaumont TX","FCS"),
        G("Incarnate Word","Northwestern State", "Sat 2:00 PM","ESPN+",  "Southland", "Turpin Stadium, Natchitoches LA","FCS"),
        G("North Alabama","West Florida",        "Sat 2:00 PM","ESPN+",  "UAC",       "Pen-Air Field, Pensacola FL","FCS"),
        G("West Georgia","Eastern Kentucky",     "Sat 2:00 PM","ESPN+",  "UAC",       "Roy Kidd Stadium, Richmond KY","FCS"),
        G("Tennessee State","SE Missouri State", "Sat 2:00 PM","ESPN+",  "OVC",       "Houck Stadium, Cape Girardeau MO","FCS"),
        G("UT Martin","Western Illinois",        "Sat 2:00 PM","ESPN+",  "OVC",       "Hanson Field, Macomb IL","FCS"),
        G("Morehead State","Lindenwood",         "Sat 2:00 PM","ESPN+",  "OVC",       "Hunter Stadium, Saint Charles MO","FCS"),
        G("San Diego","Davidson",                "Sat 2:00 PM","ESPN+",  "Pioneer",   "Richardson Stadium, Davidson NC","FCS"),
        # ── SATURDAY Sep 19 — 3:30 PM — FBS ─────────────────────────────
        G("Florida State","Alabama",             "Sat 3:30 PM","ABC",    "SEC",       "Bryant-Denny Stadium, Tuscaloosa AL"),
        G("Kentucky","Texas A&M",                "Sat 3:30 PM","ESPN",   "SEC",       "Kyle Field, College Station TX"),
        G("SMU","Louisville",                    "Sat 3:30 PM","ESPN2",  "ACC",       "L&N Federal Credit Union Stadium, Louisville KY"),
        G("UTEP","Michigan",                     "Sat 3:30 PM","BTN",    "Big Ten",   "Michigan Stadium, Ann Arbor MI"),
        G("USC","Rutgers",                       "Sat 3:30 PM","CBS",    "Big Ten",   "SHI Stadium, Piscataway NJ"),
        G("Utah State","Utah",                   "Sat 3:30 PM","FOX",    "Big 12",    "Rice-Eccles Stadium, Salt Lake City UT"),
        G("Miami OH","Cincinnati",               "Sat 3:30 PM","ESPN+",  "Big 12",    "Nippert Stadium, Cincinnati OH"),
        G("Stonehill","UMass",                   "Sat 3:30 PM","ESPN+",  "MAC",       "Warren McGuirk Alumni Stadium, Amherst MA","FCS"),
        G("Duquesne","Washington State",         "Sat 3:30 PM","USA",    "Pac-12",    "Gesa Field, Pullman WA","FCS"),
        G("Wagner","California",                 "Sat 3:30 PM","ACCN",   "ACC",       "California Memorial Stadium, Berkeley CA","FCS"),
        # ── FCS 3:00-3:30 PM ─────────────────────────────────────────────
        G("North Dakota State","Missouri State", "Sat 3:00 PM","ESPN+",  "MVFC",      "Plaster Stadium, Springfield MO","FCS"),
        G("Jackson State","Southern",            "Sat 3:00 PM","ESPN+",  "SWAC",      "A.W. Mumford Stadium, Baton Rouge LA","FCS"),
        G("Florida A&M","Bethune-Cookman",       "Sat 3:00 PM","ESPN+",  "SWAC",      "Bragg Memorial Stadium, Tallahassee FL","FCS"),
        G("Norfolk State","South Carolina State","Sat 3:00 PM","ESPN+",  "MEAC",      "Oliver C. Dawson Stadium, Orangeburg SC","FCS"),
        G("Nicholls","Stephen F. Austin",        "Sat 3:00 PM","ESPN+",  "Southland", "Homer Bryce Stadium, Nacogdoches TX","FCS"),
        G("SE Louisiana","East Texas A&M",       "Sat 3:00 PM","ESPN+",  "Southland", "Memorial Stadium, Commerce TX","FCS"),
        G("Tarleton State","Central Arkansas",   "Sat 3:00 PM","ESPN+",  "UAC",       "Estes Stadium, Conway AR","FCS"),
        G("Bryant","Sacred Heart",               "Sat 3:30 PM","NEC+",   "NEC",       "Higgins Stadium, Fairfield CT","FCS"),
        # ── SATURDAY Sep 19 — 4:00 PM ────────────────────────────────────
        G("Stanford","Duke",                     "Sat 4:00 PM","CW",     "ACC",       "Wallace Wade Stadium, Durham NC"),
        G("Louisiana Tech","Baylor",             "Sat 4:00 PM","ESPNU",  "Big 12",    "McLane Stadium, Waco TX"),
        G("Northern Iowa","Iowa",                "Sat 4:00 PM","FS1",    "Big Ten",   "Kinnick Stadium, Iowa City IA","FCS"),
        G("WKU","Indiana",                       "Sat 4:00 PM","Peacock","Big Ten",   "Memorial Stadium, Bloomington IN","FCS"),
        G("Ball State","Liberty",                "Sat 4:00 PM","ESPN+",  "CUSA",      "Williams Stadium, Lynchburg VA"),
        G("Southeastern Louisiana","ULM",        "Sat 4:30 PM","ESPN+",  "Sun Belt",  "Malone Stadium, Monroe LA","FCS"),
        # ── FCS 4:00-5:00 PM ─────────────────────────────────────────────
        G("Prairie View A&M","Mississippi Valley State","Sat 5:00 PM","ESPN+","SWAC", "Panther Stadium, Prairie View TX","FCS"),
        G("Texas Southern","Arkansas-Pine Bluff","Sat 5:00 PM","—",     "SWAC",       "Simmons Bank Liberty Stadium, Memphis TN","FCS"),
        # ── SATURDAY Sep 19 — 6:00-7:00 PM ──────────────────────────────
        G("Charlotte","App State",               "Sat 6:00 PM","ESPN+",  "Sun Belt",  "Kidd Brewer Stadium, Boone NC"),
        G("FIU","Florida Atlantic",              "Sat 6:00 PM","ESPN+",  "AAC",       "FAU Stadium, Boca Raton FL"),
        G("East Carolina","Old Dominion",        "Sat 6:00 PM","ESPN+",  "Sun Belt",  "Kornblau Field, Norfolk VA"),
        G("Marshall","Missouri State",           "Sat 6:30 PM","CBSSN",  "Sun Belt",  "Plaster Stadium, Springfield MO"),
        G("Georgia Southern","Jacksonville St",  "Sat 7:00 PM","ESPN+",  "CUSA",      "Toyota Field, Jacksonville AL"),
        G("Nevada","Middle Tennessee",           "Sat 7:00 PM","ESPN+",  "CUSA",      "Floyd Stadium, Murfreesboro TN"),
        G("WMU","Rice",                          "Sat 7:00 PM","ESPN+",  "AAC",       "Rice Stadium, Houston TX"),
        G("Ohio","South Alabama",                "Sat 7:00 PM","ESPN+",  "Sun Belt",  "Hancock Whitney Stadium, Mobile AL"),
        G("Georgia State","UCF",                 "Sat 7:00 PM","ESPN+",  "Big 12",    "Acrisure Bounce House, Orlando FL"),
        G("Troy","Missouri",                     "Sat 7:00 PM","SECN+",  "SEC",       "Faurot Field, Columbia MO","FCS"),
        G("UConn","Southern Miss",               "Sat 7:00 PM","ESPN+",  "CUSA",      "M.M. Roberts Stadium, Hattiesburg MS"),
        G("Murray State","Oklahoma State",       "Sat 7:00 PM","ESPN+",  "Big 12",    "Boone Pickens Stadium, Stillwater OK","FCS"),
        G("Delaware State","USF",                "Sat 7:00 PM","ESPN+",  "AAC",       "Raymond James Stadium, Tampa FL","FCS"),
        G("UT Martin","Memphis",                 "Sat 7:00 PM","ESPN+",  "AAC",       "Simmons Bank Liberty Stadium, Memphis TN","FCS"),
        G("East Texas A&M","Tulsa",              "Sat 8:00 PM","ESPN+",  "AAC",       "H.A. Chapman Stadium, Tulsa OK","FCS"),
        G("Arkansas State","TCU",                "Sat 8:00 PM","ESPNU",  "Big 12",    "Amon G. Carter Stadium, Fort Worth TX"),
        G("UAB","Louisiana",                     "Sat 8:00 PM","ESPN+",  "Sun Belt",  "Cajun Field, Lafayette LA"),
        G("UTSA","Texas",                        "Sat 8:00 PM","SECN+",  "SEC",       "Darrell K Royal Stadium, Austin TX"),
        G("Grambling State","TCU",               "Sat 8:00 PM","ESPN+",  "Big 12",    "Amon G. Carter Stadium, Fort Worth TX","FCS"),
        G("Prairie View A&M","Baylor",           "Sat 8:00 PM","ESPN+",  "Big 12",    "McLane Stadium, Waco TX","FCS"),
        # ── SATURDAY Sep 19 — 7:15-7:30 PM ──────────────────────────────
        G("EWU","Washington",                    "Sat 7:15 PM","BTN",    "Big Ten",   "Husky Stadium, Seattle WA","FCS"),
        G("North Dakota","Nebraska",             "Sat 7:15 PM","BTN",    "Big Ten",   "Memorial Stadium, Lincoln NE","FCS"),
        G("Colorado","Northwestern",             "Sat 7:30 PM","FOX",    "Big Ten",   "Ryan Field, Evanston IL"),
        G("Michigan State","Notre Dame",         "Sat 7:30 PM","NBC",    "Ind.",      "Notre Dame Stadium, South Bend IN"),
        G("Virginia Tech","Maryland",            "Sat 7:30 PM","FS1",    "Big Ten",   "SECU Stadium, College Park MD"),
        G("WVU","Virginia",                      "Sat 7:30 PM","ACCN",   "ACC",       "Bank of America Stadium, Charlotte NC",neutral=True),
        G("LSU","Ole Miss",                      "Sat 7:30 PM","ABC",    "SEC",       "Vaught-Hemingway Stadium, Oxford MS"),
        G("New Mexico","Oklahoma",               "Sat 7:30 PM","ESPN2",  "SEC",       "Gaylord Family Stadium, Norman OK"),
        G("BYU","Colorado State",                "Sat 7:30 PM","CBS",    "Pac-12",    "Canvas Stadium, Fort Collins CO"),
        G("Florida","Auburn",                    "Sat 7:00 PM","ESPN",   "SEC",       "Jordan-Hare Stadium, Auburn AL"),
        G("Kennesaw State","Tennessee",          "Sat 7:45 PM","SECN",   "SEC",       "Neyland Stadium, Knoxville TN","FCS"),
        G("Mississippi State","South Carolina",  "Sat 4:15 PM","SECN+",  "SEC",       "Williams-Brice Stadium, Columbia SC"),
        G("Nicholls","Sam Houston State",        "Sat 7:00 PM","ESPN+",  "CUSA",      "Bowers Stadium, Huntsville TX","FCS"),
        # ── SATURDAY Sep 19 — Late Night ─────────────────────────────────
        G("South Dakota","Boise State",          "Sat 10:00 PM","CBSSN", "Pac-12",    "Albertsons Stadium, Boise ID","FCS"),
        G("James Madison","San Diego State",     "Sat 10:00 PM","CW",    "MWC",       "Snapdragon Stadium, San Diego CA"),
        G("NIU","Arizona",                       "Sat 10:30 PM","TNT",   "Big 12",    "Arizona Stadium, Tucson AZ"),
        G("NDSU","Sacramento State",             "Sat 10:30 PM","ESPN",  "Pac-12",    "Hornet Stadium, Sacramento CA","FCS"),
        G("Montana","Oregon State",              "Sat 11:00 PM","USA",   "Pac-12",    "Reser Stadium, Corvallis OR","FCS"),
        G("Fresno State","San Jose State",       "Sat 11:00 PM","FS1",   "MWC",       "CEFCU Stadium, San Jose CA"),
        G("Purdue","UCLA",                       "Sat 11:00 PM","BTN",   "Big Ten",   "Rose Bowl, Pasadena CA"),
    ],
    4: [  # Week 4 — Sep 24-27
        G("Alabama","Georgia",            "3:30 PM","CBS","SEC","Sanford Stadium, Athens GA"),
        G("Texas A&M","LSU",              "7:30 PM","ESPN","SEC","Tiger Stadium, Baton Rouge LA"),
        G("Iowa","Ohio State",            "12:00 PM","FOX","Big Ten","Ohio Stadium"),
        G("Penn State","Michigan",        "7:30 PM","NBC","Big Ten","Michigan Stadium"),
        G("Oregon","Washington",          "3:30 PM","ABC","Big Ten","Husky Stadium, Seattle WA"),
        G("Clemson","Florida State",      "3:30 PM","ESPN","ACC","Doak Campbell Stadium"),
        G("Texas","Ole Miss",             "7:30 PM","ABC","SEC","Vaught-Hemingway Stadium"),
        G("Tennessee","Missouri",         "12:00 PM","ESPN","SEC","Memorial Stadium, Columbia MO"),
        G("Notre Dame","Louisville",      "7:30 PM","NBC","ACC","Notre Dame Stadium"),
        G("Arizona State","Kansas State", "3:30 PM","FS1","Big 12","Bill Snyder Family Stadium"),
        G("Utah","BYU",                   "8:30 PM","ESPN","Big 12","LaVell Edwards Stadium, Provo UT"),
        G("Georgia Tech","Clemson",       "3:30 PM","ACCN","ACC","Memorial Stadium, Clemson SC"),
        G("Coastal Carolina","App State", "7:30 PM","ESPN+","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        G("South Dakota St","North Dakota St","4:00 PM","ESPN+","MVFC","Fargodome, Fargo ND","FCS"),
        G("Montana","Cal Poly",           "3:00 PM","ESPN+","Big Sky","Spanos Stadium, San Luis Obispo CA","FCS"),
        G("Weber State","Eastern Washington","3:00 PM","ESPN+","Big Sky","Roos Field, Cheney WA","FCS"),
        G("Ferris State","Saginaw Valley","1:00 PM","—","GLIAC","Wickes Gridiron, University Center MI","D-II"),
        G("Delta State","Valdosta State", "3:00 PM","—","GSC","Bazemore-Hyder Stadium, Valdosta GA","D-II"),
        G("North Central","Carthage",     "1:00 PM","—","CCIW","Rattan Park, Kenosha WI","D-III"),
        G("Mount Union","Baldwin Wallace","1:00 PM","—","OAC","Finnie Stadium, Berea OH","D-III"),
    ],
    5: [  # Week 5 — Oct 1-4
        G("Georgia","Ole Miss",           "3:30 PM","CBS","SEC","Vaught-Hemingway Stadium"),
        G("Alabama","Tennessee",          "3:30 PM","ABC","SEC","Neyland Stadium, Knoxville TN"),
        G("Ohio State","Penn State",      "7:30 PM","NBC","Big Ten","Ohio Stadium"),
        G("Texas","Texas A&M",            "7:30 PM","ESPN","SEC","Kyle Field, College Station TX"),
        G("Michigan","Oregon",            "3:30 PM","FOX","Big Ten","Autzen Stadium"),
        G("Miami","Clemson",              "7:30 PM","ABC","ACC","Memorial Stadium, Clemson SC"),
        G("Oklahoma State","TCU",         "3:30 PM","FS1","Big 12","Amon G. Carter Stadium, Fort Worth TX"),
        G("Iowa","Michigan State",        "12:00 PM","BTN","Big Ten","Spartan Stadium, East Lansing MI"),
        G("Utah","Colorado",              "10:00 PM","ESPN","Big 12","Folsom Field, Boulder CO"),
        G("Notre Dame","Virginia Tech",   "7:30 PM","NBC","ACC","Notre Dame Stadium"),
        G("Coastal Carolina","Georgia State","5:00 PM","ESPN+","Sun Belt","Georgia State Stadium, Atlanta GA"),
        G("James Madison","App State",    "3:30 PM","ESPN+","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        G("North Dakota St","South Dakota","4:00 PM","ESPN+","MVFC","DakotaDome, Vermillion SD","FCS"),
        G("Montana State","Weber State",  "3:00 PM","ESPN+","Big Sky","Stewart Stadium, Ogden UT","FCS"),
        G("Ferris State","Michigan Tech", "1:00 PM","—","GLIAC","Sherman Field, Houghton MI","D-II"),
        G("Delta State","Henderson State","2:00 PM","—","GSC","Carpenter-Haygood Stadium, Arkadelphia AR","D-II"),
        G("North Central","Illinois Wesleyan","1:00 PM","—","CCIW","Tucci Stadium, Bloomington IL","D-III"),
        G("Mount Union","Heidelberg",     "1:00 PM","—","OAC","Hoernemann Stadium, Tiffin OH","D-III"),
    ],
    6: [  # Week 6 — Oct 8-11 (Red River Rivalry)
        # ── THURSDAY OCT 8 ──
        G("USF","UTSA",                   "Thu 7:30 PM","ESPN","AAC","Alamodome, San Antonio TX"),
        G("South Alabama","Appalachian State","Thu 7:30 PM","ESPN2","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        G("Missouri State","WKU",         "Thu 7:00 PM","CBSSN","C-USA","L.T. Smith Stadium, Bowling Green KY"),
        G("Sam Houston","Liberty",        "Thu 7:00 PM","ESPNU","C-USA","Williams Stadium, Lynchburg VA"),
        # ── FRIDAY OCT 9 ──
        G("Florida State","Louisville",   "Fri 7:00 PM","ESPN","ACC","L&N Federal Credit Union Stadium, Louisville KY"),
        G("Iowa","Washington",            "Fri 9:00 PM","FOX","Big Ten","Husky Stadium, Seattle WA"),
        G("Wyoming","San Jose State",     "Fri 9:00 PM","CBSSN","MWC","CEFCU Stadium, San Jose CA"),
        G("Washington State","Utah State","Fri 9:00 PM","The CW","Pac-12","Maverik Stadium, Logan UT"),
        G("Iowa State","BYU",             "Fri 10:15 PM","ESPN","Big 12","LaVell Edwards Stadium, Provo UT"),
        # ── SATURDAY OCT 10 — ACC ──
        G("North Carolina","Pitt",        "Sat 12:00 PM","ESPN","ACC","Acrisure Stadium, Pittsburgh PA"),
        G("Wake Forest","NC State",       "Sat 12:00 PM","The CW","ACC","Carter-Finley Stadium, Raleigh NC"),
        G("Duke","Georgia Tech",          "Sat 3:30 PM","ESPN2","ACC","Bobby Dodd Stadium, Atlanta GA"),
        G("Stanford","Notre Dame",        "Sat 3:30 PM","NBC","ACC","Notre Dame Stadium, South Bend IN"),
        G("Virginia Tech","California",   "Sat 3:30 PM","ACCN","ACC","California Memorial Stadium, Berkeley CA"),
        G("Syracuse","Virginia",          "Sat 7:30 PM","ACCN","ACC","Scott Stadium, Charlottesville VA"),
        # ── SATURDAY OCT 10 — AAC ──
        G("Tulane","Army",                "Sat 12:00 PM","CBSSN","AAC","Michie Stadium, West Point NY"),
        G("Charlotte","North Texas",      "Sat 3:30 PM","ESPN+","AAC","DATCU Stadium, Denton TX"),
        G("Tulsa","Navy",                 "Sat 3:30 PM","CBSSN","AAC","Navy-Marine Corps Memorial Stadium, Annapolis MD"),
        G("UConn","Temple",               "Sat 3:45 PM","ESPNU","AAC","Lincoln Financial Field, Philadelphia PA"),
        G("Rice","East Carolina",         "Sat 4:00 PM","ESPN+","AAC","Dowdy-Ficklen Stadium, Greenville NC"),
        G("UAB","Memphis",                "Sat 7:00 PM","ESPN2","AAC","Simmons Bank Liberty Stadium, Memphis TN"),
        # ── SATURDAY OCT 10 — Big 12 ──
        G("Texas","Oklahoma",             "Sat 3:30 PM","ABC","Neutral","Cotton Bowl, Dallas TX",True),
        G("Arizona","West Virginia",      "Sat 12:00 PM","TNT","Big 12","Mountaineer Field, Morgantown WV"),
        G("UCF","Oklahoma State",         "Sat 12:00 PM","ESPN2","Big 12","Boone Pickens Stadium, Stillwater OK"),
        G("Houston","Kansas State",       "Sat 3:30 PM","FOX","Big 12","Bill Snyder Family Stadium, Manhattan KS"),
        G("Kansas","Utah",                "Sat 10:15 PM","ESPN","Big 12","Rice-Eccles Stadium, Salt Lake City UT"),
        G("Hawaii","Arizona State",       "Sat 10:30 PM","FS1","Big 12","Mountain America Stadium, Tempe AZ"),
        # ── SATURDAY OCT 10 — Big Ten ──
        G("Indiana","Nebraska",           "Sat 12:00 PM","FOX","Big Ten","Memorial Stadium, Lincoln NE"),
        G("Ball State","Northwestern",    "Sat 12:30 PM","BTN","Big Ten","Ryan Field, Evanston IL"),
        G("UCLA","Oregon",                "Sat 3:30 PM","CBS","Big Ten","Autzen Stadium, Eugene OR"),
        G("Illinois","Michigan State",    "Sat 3:30 PM","FS1","Big Ten","Spartan Stadium, East Lansing MI"),
        G("Maryland","Ohio State",        "Sat 4:15 PM","BTN","Big Ten","Ohio Stadium, Columbus OH"),
        G("USC","Penn State",             "Sat 7:30 PM","NBC","Big Ten","Beaver Stadium, University Park PA"),
        G("Minnesota","Purdue",           "Sat 8:00 PM","BTN","Big Ten","Ross-Ade Stadium, West Lafayette IN"),
        # ── SATURDAY OCT 10 — MAC ──
        G("Sacramento State","Bowling Green","Sat 12:00 PM","ESPN+","MAC","Doyt Perry Stadium, Bowling Green OH"),
        G("Miami (Ohio)","UMass",         "Sat 2:00 PM","ESPN+","MAC","McGuirk Alumni Stadium, Amherst MA"),
        G("Eastern Michigan","Akron",     "Sat 3:30 PM","ESPN+","MAC","InfoCision Stadium, Akron OH"),
        G("Central Michigan","Ohio",      "Sat 3:30 PM","ESPN+","MAC","Peden Stadium, Athens OH"),
        G("Buffalo","Toledo",             "Sat 3:30 PM","ESPN+","MAC","Glass Bowl, Toledo OH"),
        G("Kent State","Western Michigan","Sat 3:30 PM","ESPN+","MAC","Waldo Stadium, Kalamazoo MI"),
        # ── SATURDAY OCT 10 — MWC ──
        G("North Dakota State","UNLV",    "Sat 7:00 PM","The CW","MWC","Allegiant Stadium, Las Vegas NV"),
        G("Nevada","UTEP",                "Sat 7:00 PM","FS1","MWC","Sun Bowl, El Paso TX"),
        G("Air Force","Northern Illinois","Sat 7:30 PM","CBSSN","MWC","Huskie Stadium, DeKalb IL"),
        G("San Diego State","Oregon State","Sat 6:00 PM","USA","Pac-12","Reser Stadium, Corvallis OR"),
        G("Boise State","Fresno State",   "Sat 10:30 PM","The CW","MWC","Bulldog Stadium, Fresno CA"),
        # ── SATURDAY OCT 10 — SEC ──
        G("Texas A&M","Missouri",         "Sat 12:00 PM","ABC","SEC","Memorial Stadium, Columbia MO"),
        G("South Carolina","Florida",     "Sat 12:45 PM","SECN","SEC","Ben Hill Griffin Stadium, Gainesville FL"),
        G("Ole Miss","Vanderbilt",        "Sat 3:30 PM","ESPN","SEC","FirstBank Stadium, Nashville TN"),
        G("Tennessee","Arkansas",         "Sat 4:15 PM","SECN","SEC","Donald W. Reynolds Razorback Stadium, Fayetteville AR"),
        G("LSU","Kentucky",               "Sat 7:00 PM","ESPN","SEC","Kroger Field, Lexington KY"),
        G("Georgia","Alabama",            "Sat 7:30 PM","ABC","SEC","Bryant-Denny Stadium, Tuscaloosa AL"),
        # ── SATURDAY OCT 10 — Sun Belt ──
        G("Old Dominion","Appalachian State","Sat 1:00 PM","ESPN+","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        G("Coastal Carolina","Marshall",  "Sat 7:00 PM","ESPN+","Sun Belt","Joan C. Edwards Stadium, Huntington WV"),
        G("James Madison","Georgia Southern","Sat 7:30 PM","ESPNU","Sun Belt","Paulson Stadium, Statesboro GA"),
        G("Louisiana","Louisiana Tech",   "Sat 7:30 PM","ESPN+","Sun Belt","Joe Aillet Stadium, Ruston LA"),
    ],
    7: [  # Week 7 — Oct 15-17 (HardRock Bet slate)
        # THURSDAY OCT 15
        G("ECU","UAB",                        "Thu 7:30 PM","ESPN","American","Protective Stadium, Birmingham AL"),
        G("Georgia Southern","Old Dominion",  "Thu 7:30 PM","ESPN2","Sun Belt","SB Ballard Stadium, Norfolk VA"),
        G("Colorado State","Texas State",     "Thu 8:00 PM","CBSSN","Pac-12","Bobcat Stadium, San Marcos TX"),
        # FRIDAY OCT 16
        G("Memphis","Tulane",                 "Fri 7:30 PM","ESPN","American","Yulman Stadium, New Orleans LA"),
        G("Washington","Purdue",              "Fri 8:00 PM","FOX","Big Ten","Ross-Ade Stadium, West Lafayette IN"),
        G("Appalachian St","Coastal Carolina","Fri 8:00 PM","ESPN2","Sun Belt","Brooks Stadium, Conway SC"),
        # SATURDAY OCT 17 — ACC
        G("Pitt","Boston College",            "Sat 12:00 PM","ESPN2","ACC","Alumni Stadium, Chestnut Hill MA"),
        G("Virginia","SMU",                   "Sat 12:00 PM","The CW","ACC","Gerald J. Ford Stadium, Dallas TX"),
        G("North Carolina","Duke",            "Sat 3:30 PM","ESPN2","ACC","Wallace Wade Stadium, Durham NC"),
        G("Georgia Tech","Virginia Tech",     "Sat 3:30 PM","ACCN","ACC","Lane Stadium, Blacksburg VA"),
        G("Florida State","Miami",            "Sat 7:00 PM","ESPN","ACC","Hard Rock Stadium, Miami FL"),
        G("Louisville","Syracuse",            "Sat 7:30 PM","ACCN","ACC","JMA Wireless Dome, Syracuse NY"),
        G("Wake Forest","California",         "Sat 10:30 PM","ESPN2","ACC","California Memorial Stadium, Berkeley CA"),
        # SATURDAY OCT 17 — American
        G("Florida Atlantic","Army",          "Sat 12:00 PM","CBSSN","American","Michie Stadium, West Point NY"),
        G("Navy","UTSA",                      "Sat 8:00 PM","ESPNU","American","Alamodome, San Antonio TX"),
        # SATURDAY OCT 17 — Big 12
        G("Cincinnati","West Virginia",       "Sat 12:00 PM","TNT","Big 12","Milan Puskar Stadium, Morgantown WV"),
        G("Kansas","Kansas State",            "Sat 12:00 PM","FS1","Big 12","Bill Snyder Family Stadium, Manhattan KS"),
        G("Arizona State","Texas Tech",       "Sat 3:30 PM","FOX","Big 12","Jones AT&T Stadium, Lubbock TX"),
        G("TCU","Baylor",                     "Sat 7:00 PM","FS1","Big 12","McLane Stadium, Waco TX"),
        G("Oklahoma State","Houston",         "Sat 7:30 PM","FOX","Big 12","TDECU Stadium, Houston TX"),
        G("Notre Dame","BYU",                 "Sat 7:30 PM","ABC","Big 12","LaVell Edwards Stadium, Provo UT"),
        G("Utah","Colorado",                  "Sat 10:15 PM","ESPN","Big 12","Folsom Field, Boulder CO"),
        # SATURDAY OCT 17 — Big Ten
        G("Ohio State","Indiana",             "Sat 12:00 PM","FOX","Big Ten","Memorial Stadium, Bloomington IN"),
        G("Northwestern","Michigan State",    "Sat 12:00 PM","Peacock","Big Ten","Spartan Stadium, East Lansing MI"),
        G("Rutgers","Maryland",               "Sat 12:30 PM","BTN","Big Ten","SECU Stadium, College Park MD"),
        G("Penn State","Michigan",            "Sat 3:30 PM","CBS","Big Ten","Michigan Stadium, Ann Arbor MI"),
        G("Wisconsin","UCLA",                 "Sat 7:30 PM","NBC","Big Ten","Rose Bowl, Pasadena CA"),
        G("Nebraska","Oregon",                "Sat 11:00 PM","FOX","Big Ten","Autzen Stadium, Eugene OR"),
        # SATURDAY OCT 17 — MAC
        G("Ball State","Bowling Green",       "Sat 12:00 PM","ESPN+","MAC","Doyt Perry Stadium, Bowling Green OH"),
        G("UMass","Buffalo",                  "Sat 1:00 PM","ESPN+","MAC","UB Stadium, Amherst NY"),
        G("Western Michigan","Central Michigan","Sat 1:30 PM","ESPN+","MAC","Kelly/Shorts Stadium, Mount Pleasant MI"),
        G("Toledo","Eastern Michigan",        "Sat 3:30 PM","ESPN+","MAC","Rynearson Stadium, Ypsilanti MI"),
        G("Akron","Miami (OH)",               "Sat 3:30 PM","ESPN+","MAC","Yager Stadium, Oxford OH"),
        # SATURDAY OCT 17 — Mountain West
        G("Northern Illinois","Wyoming",      "Sat 3:30 PM","The CW","MWC","War Memorial Stadium, Laramie WY"),
        G("UNLV","Air Force",                 "Sat 3:30 PM","CBSSN","MWC","Falcon Stadium, Colorado Springs CO"),
        G("Nevada","North Dakota St",         "Sat 7:00 PM","CBSSN","MWC","Fargodome, Fargo ND"),
        G("New Mexico","Hawaii",              "Sat 10:30 PM","FS1","MWC","Clarence T.C. Ching Athletics Complex, Honolulu HI"),
        # SATURDAY OCT 17 — Pac-12
        G("Washington State","Oregon State",  "Sat 6:00 PM","USA","Pac-12","Reser Stadium, Corvallis OR"),
        G("Fresno State","San Diego State",   "Sat 10:30 PM","CBSSN","Pac-12","Snapdragon Stadium, San Diego CA"),
        # SATURDAY OCT 17 — SEC
        G("Florida","Texas",                  "Sat 12:00 PM","ABC","SEC","Darrell K Royal Stadium, Austin TX"),
        G("Mississippi State","LSU",          "Sat 12:00 PM","ESPN","SEC","Tiger Stadium, Baton Rouge LA"),
        G("Alabama","Tennessee",              "Sat 3:30 PM","ABC","SEC","Neyland Stadium, Knoxville TN"),
        G("Auburn","Georgia",                 "Sat 3:30 PM","ESPN","SEC","Sanford Stadium, Athens GA"),
        G("Missouri","Ole Miss",              "Sat 3:30 PM","SECN","SEC","Vaught-Hemingway Stadium, Oxford MS"),
        G("Arkansas","Vanderbilt",            "Sat 7:00 PM","ESPN2","SEC","FirstBank Stadium, Nashville TN"),
        G("Kentucky","Oklahoma",              "Sat 7:30 PM","SECN","SEC","Gaylord Family Stadium, Norman OK"),
        # SATURDAY OCT 17 — Sun Belt
        G("Georgia State","James Madison",    "Sat 12:00 PM","ESPNU","Sun Belt","Bridgeforth Stadium, Harrisonburg VA"),
        G("Troy","Louisiana",                 "Sat 5:00 PM","ESPN+","Sun Belt","Cajun Field, Lafayette LA"),
        G("Arkansas State","Southern Miss",   "Sat 7:00 PM","ESPN+","Sun Belt","M.M. Roberts Stadium, Hattiesburg MS"),
        # FCS
        G("North Dakota St","Nevada",         "Sat 7:00 PM","CBSSN","MVFC","Fargodome, Fargo ND","FCS"),
        G("Delaware","Villanova",             "Sat 3:30 PM","ESPN+","CAA","Villanova Stadium, Villanova PA","FCS"),
        G("Montana State","Eastern Washington","Sat 3:00 PM","ESPN+","Big Sky","Bobcat Stadium, Bozeman MT","FCS"),
        # D-II / D-III
        G("Ferris State","Northwood",         "Sat 1:00 PM","—","GLIAC","Ferris State Stadium, Big Rapids MI","D-II"),
        G("Mount Union","Heidelberg",         "Sat 1:00 PM","—","OAC","Hoernemann Stadium, Tiffin OH","D-III"),
        G("North Central","Wheaton IL",       "Sat 1:00 PM","—","CCIW","Anderson Athletic Complex, Wheaton IL","D-III"),
    ],
    8: [  # Week 8 — Oct 22-24
        # Thursday Oct 22
        G("East Carolina","Memphis",         "Thu 7:30 PM","ESPN2","American","Simmons Bank Liberty Stadium, Memphis TN"),
        G("James Madison","App State",       "Thu 7:00 PM","ESPNU","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        # Friday Oct 23
        G("Duke","Virginia",                 "Fri 7:00 PM","ESPN","ACC","Scott Stadium, Charlottesville VA"),
        G("UMass","UConn",                   "Fri 7:00 PM","CBSSN","Non-Conf","Rentschler Field, East Hartford CT"),
        G("Army","Tulsa",                    "Fri 8:30 PM","ESPN2","Non-Conf","H.A. Chapman Stadium, Tulsa OK"),
        G("Air Force","Wyoming",             "Fri 9:00 PM","The CW","Mountain West","War Memorial Stadium, Laramie WY"),
        G("NC State","Stanford",             "Fri 10:30 PM","ESPN","ACC","Stanford Stadium, Stanford CA"),
        # Saturday Oct 24 — ACC
        G("Pitt","Miami",                    "Sat 12:00 PM","ESPN","ACC","Hard Rock Stadium, Miami Gardens FL"),
        G("California","SMU",                "Sat 12:00 PM","The CW","ACC","Gerald J. Ford Stadium, Dallas TX"),
        G("Boston College","Georgia Tech",   "Sat 3:30 PM","ACCN","ACC","Bobby Dodd Stadium, Atlanta GA"),
        G("Virginia Tech","Clemson",         "Sat 7:00 PM","ESPN","ACC","Memorial Stadium, Clemson SC"),
        G("Syracuse","North Carolina",       "Sat 7:30 PM","ACCN","ACC","Kenan Stadium, Chapel Hill NC"),
        # Saturday Oct 24 — American
        G("Rice","FAU",                      "Sat 12:00 PM","ESPNU","American","FAU Stadium, Boca Raton FL"),
        G("North Texas","Navy",              "Sat 3:30 PM","CBSSN","American","Navy-Marine Corps Memorial Stadium, Annapolis MD"),
        G("UTSA","Tulane",                   "Sat 8:00 PM","ESPNU","American","Yulman Stadium, New Orleans LA"),
        # Saturday Oct 24 — Big 12
        G("Texas Tech","Cincinnati",         "Sat 12:00 PM","FS1","Big 12","Nippert Stadium, Cincinnati OH"),
        G("West Virginia","TCU",             "Sat 12:00 PM","ESPN2","Big 12","Amon G. Carter Stadium, Fort Worth TX"),
        G("Baylor","Kansas",                 "Sat 1:00 PM","TNT","Big 12","David Booth Kansas Memorial Stadium, Lawrence KS"),
        G("BYU","UCF",                       "Sat 3:30 PM","FOX","Big 12","FBC Mortgage Stadium, Orlando FL"),
        G("Kansas State","Arizona State",    "Sat 3:45 PM","ESPN2","Big 12","Mountain America Stadium, Tempe AZ"),
        G("Colorado","Oklahoma State",       "Sat 7:00 PM","FS1","Big 12","Boone Pickens Stadium, Stillwater OK"),
        G("Iowa State","Arizona",            "Sat 7:30 PM","ESPN2","Big 12","Arizona Stadium, Tucson AZ"),
        G("Houston","Utah",                  "Sat 10:15 PM","ESPN","Big 12","Rice-Eccles Stadium, Salt Lake City UT"),
        # Saturday Oct 24 — Big Ten
        G("Indiana","Michigan",              "Sat 12:00 PM","FOX","Big Ten","Michigan Stadium, Ann Arbor MI"),
        G("Rutgers","Northwestern",          "Sat 12:00 PM","Peacock","Big Ten","Ryan Field, Evanston IL"),
        G("Oregon","Illinois",               "Sat 3:00 PM","BTN","Big Ten","Memorial Stadium, Champaign IL"),
        G("Iowa","Minnesota",                "Sat 3:30 PM","FS1","Big Ten","Huntington Bank Stadium, Minneapolis MN"),
        G("Michigan State","UCLA",           "Sat 3:30 PM","CBS","Big Ten","Rose Bowl, Pasadena CA"),
        G("USC","Wisconsin",                 "Sat 7:30 PM","NBC","Big Ten","Camp Randall Stadium, Madison WI"),
        # Saturday Oct 24 — MAC
        G("Western Michigan","Toledo",       "Sat 12:00 PM","CBSSN","MAC","Glass Bowl, Toledo OH"),
        G("Akron","Kent State",              "Sat 1:00 PM","ESPN+","MAC","Dix Stadium, Kent OH"),
        G("Miami (OH)","Central Michigan",   "Sat 1:00 PM","ESPN+","MAC","Kelly/Shorts Stadium, Mount Pleasant MI"),
        G("Bowling Green","Buffalo",         "Sat 3:30 PM","ESPN+","MAC","UB Stadium, Amherst NY"),
        G("Sacramento State","Ball State",   "Sat 3:30 PM","ESPN+","MAC","Scheumann Stadium, Muncie IN","FCS"),
        G("Eastern Michigan","Ohio",         "Sat 4:00 PM","ESPNU","MAC","Peden Stadium, Athens OH"),
        # Saturday Oct 24 — Mountain West
        G("Hawaii","Northern Illinois",      "Sat 3:30 PM","MW+","Non-Conf","Huskie Stadium, DeKalb IL"),
        G("San Jose State","Nevada",         "Sat 5:00 PM","MW+","Mountain West","Mackay Stadium, Reno NV"),
        G("North Dakota State","New Mexico", "Sat 10:00 PM","The CW","Mountain West","University Stadium, Albuquerque NM","FCS"),
        # Saturday Oct 24 — Pac-12
        G("Boise State","Washington State",  "Sat 6:00 PM","USA","Pac-12","Gesa Field at Martin Stadium, Pullman WA"),
        G("San Diego State","Colorado State","Sat 6:30 PM","The CW","Pac-12","Canvas Stadium, Fort Collins CO"),
        G("Utah State","Texas State",        "Sat 7:30 PM","CBSSN","Pac-12","Bobcat Stadium, San Marcos TX"),
        # Saturday Oct 24 — SEC
        G("LSU","Auburn",                    "Sat 12:00 PM","ABC","SEC","Jordan-Hare Stadium, Auburn AL"),
        G("Texas A&M","Alabama",             "Sat 3:30 PM","ABC","SEC","Bryant-Denny Stadium, Tuscaloosa AL"),
        G("Oklahoma","Mississippi State",    "Sat 3:30 PM","SECN","SEC","Davis Wade Stadium, Starkville MS"),
        G("Tennessee","South Carolina",      "Sat 3:30 PM","ESPN","SEC","Williams-Brice Stadium, Columbia SC"),
        G("Ole Miss","Texas",                "Sat 7:30 PM","ABC","SEC","Darrell K Royal Stadium, Austin TX"),
        G("Vanderbilt","Kentucky",           "Sat 7:30 PM","SECN","SEC","Kroger Field, Lexington KY"),
        # Saturday Oct 24 — Sun Belt
        G("ULM","Troy",                      "Sat 4:00 PM","ESPN+","Sun Belt","Veterans Memorial Stadium, Troy AL"),
        G("Old Dominion","Louisiana Tech",   "Sat 5:00 PM","ESPN+","Sun Belt","Joe Aillet Stadium, Ruston LA"),
        G("Louisiana","Southern Miss",       "Sat 5:00 PM","ESPN+","Sun Belt","M.M. Roberts Stadium, Hattiesburg MS"),
        G("Georgia State","App State",       "Sat 7:00 PM","ESPN+","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        # FCS placeholder games (kept)
        G("North Dakota St","Northern Iowa", "4:00 PM","ESPN+","MVFC","UNI-Dome, Cedar Falls IA","FCS"),
        G("South Dakota St","South Dakota",  "4:00 PM","ESPN+","MVFC","DakotaDome, Vermillion SD","FCS"),
        G("Weber State","Idaho State",       "3:00 PM","ESPN+","Big Sky","Holt Arena, Pocatello ID","FCS"),
        # D-II placeholder games (kept)
        G("Ferris State","Davenport",        "1:00 PM","—","GLIAC","Davenport Stadium, Dearborn MI","D-II"),
        G("Delta State","Southern Arkansas", "2:00 PM","—","GSC","Mulerider Stadium, Magnolia AR","D-II"),
        # D-III placeholder games (kept)
        G("Mount Union","John Carroll",      "1:00 PM","—","OAC","Don Shula Stadium, University Heights OH","D-III"),
        G("North Central","Millikin",        "1:00 PM","—","CCIW","Harold V. Spear Stadium, Decatur IL","D-III"),
    ],
    9: [  # Week 9 — Oct 29 - Nov 1
        G("Georgia","Florida",            "3:30 PM","CBS","Neutral","TIAA Bank Field, Jacksonville FL",True),
        G("Ohio State","Nebraska",        "12:00 PM","BTN","Big Ten","Memorial Stadium, Lincoln NE"),
        G("Alabama","Texas A&M",          "7:30 PM","ESPN","SEC","Bryant-Denny Stadium"),
        G("Texas","Vanderbilt",           "7:30 PM","ESPN","SEC","Darrell K Royal Stadium"),
        G("Michigan","Indiana",           "3:30 PM","BTN","Big Ten","Michigan Stadium"),
        G("Notre Dame","Virginia Tech",   "3:30 PM","NBC","ACC","Notre Dame Stadium"),
        G("LSU","Arkansas",               "7:30 PM","ESPN2","SEC","Tiger Stadium"),
        G("Iowa","Northwestern",          "12:00 PM","BTN","Big Ten","Ryan Field, Evanston IL"),
        G("TCU","Oklahoma",               "3:30 PM","FS1","SEC","Amon G. Carter Stadium"),
        G("BYU","Cincinnati",             "8:00 PM","ESPN","Big 12","Nippert Stadium, Cincinnati OH"),
        G("Coastal Carolina","Old Dominion","5:00 PM","ESPN+","Sun Belt","Bud Light Weekend, Myrtle Beach SC"),
        G("North Dakota St","Youngstown State","4:00 PM","ESPN+","MVFC","Stambaugh Stadium, Youngstown OH","FCS"),
        G("Montana","Northern Colorado",  "3:00 PM","ESPN+","Big Sky","Nottingham Field, Greeley CO","FCS"),
        G("Sacramento St","Cal Poly",     "3:00 PM","ESPN+","Big Sky","Spanos Stadium, San Luis Obispo CA","FCS"),
        G("Ferris State","Tiffin",        "1:00 PM","—","GLIAC","Kerr-Pegula Stadium, Tiffin OH","D-II"),
        G("Delta State","Shorter",        "2:00 PM","—","GSC","Barron Stadium, Rome GA","D-II"),
        G("Mount Union","Otterbein",      "1:00 PM","—","OAC","Otterbein Stadium, Westerville OH","D-III"),
        G("North Central","Augustana IL", "1:00 PM","—","CCIW","Lindberg Stadium, Rock Island IL","D-III"),
    ],
    10: [  # Week 10 — Nov 5-8
        # — Thursday, Nov 5 —
        G("UTSA","Florida Atlantic",         "Thu 7:30 PM","ESPN",  "American","FAU Stadium, Boca Raton FL"),
        G("James Madison","Southern Miss",   "Thu 8:00 PM","ESPN2", "Sun Belt","M.M. Roberts Stadium, Hattiesburg MS"),
        # — Friday, Nov 6 —
        G("Virginia Tech","SMU",             "Fri 7:00 PM","ESPN",  "ACC","Gerald J. Ford Stadium, Dallas TX"),
        G("South Florida","East Carolina",   "Fri 7:30 PM","ESPN2", "American","Dowdy-Ficklen Stadium, Greenville NC"),
        G("Nebraska","Illinois",             "Fri 8:00 PM","FOX",   "Big Ten","Memorial Stadium, Champaign IL"),
        G("New Mexico","Nevada",             "Fri 9:00 PM","CBSSN", "Mountain West","Mackay Stadium, Reno NV"),
        G("TCU","Arizona",                   "Fri 10:15 PM","ESPN", "Big 12","Arizona Stadium, Tucson AZ"),
        # — Saturday, Nov 7 — ACC —
        G("Clemson","Syracuse",              "Sat 12:00 PM","ESPN2","ACC","JMA Wireless Dome, Syracuse NY"),
        G("Florida State","Boston College",  "Sat 12:00 PM","ACCN", "ACC","Alumni Stadium, Chestnut Hill MA"),
        G("North Carolina","UConn",          "Sat 12:00 PM","CBSSN","ACC","Rentschler Field, East Hartford CT"),
        G("Duke","NC State",                 "Sat 12:30 PM","CW",   "ACC","Carter-Finley Stadium, Raleigh NC"),
        G("Merrimack","Wake Forest",         "Sat 3:30 PM", "ACCN", "ACC","Truist Field, Winston-Salem NC","FCS"),
        G("Louisville","Georgia Tech",       "Sat 7:30 PM", "ACCN", "ACC","Bobby Dodd Stadium, Atlanta GA"),
        G("Miami","Notre Dame",              "Sat 7:30 PM", "NBC",  "ACC","Notre Dame Stadium, South Bend IN"),
        # — Saturday, Nov 7 — American —
        G("Tulsa","Tulane",                  "Sat 12:00 PM","ESPNU","American","Yulman Stadium, New Orleans LA"),
        G("Charlotte","UAB",                 "Sat 3:30 PM", "ESPN+","American","Protective Stadium, Birmingham AL"),
        G("Temple","Navy",                   "Sat 3:30 PM", "CBSSN","American","Navy-Marine Corps Memorial Stadium, Annapolis MD"),
        G("Rice","North Texas",              "Sat 4:00 PM", "ESPNU","American","Apogee Stadium, Denton TX"),
        G("Air Force","Army",                "Sat 7:30 PM", "CBS",  "American","Michie Stadium, West Point NY"),
        # — Saturday, Nov 7 — Big 12 —
        G("BYU","Utah",                      "Sat 12:00 PM","ABC",  "Big 12","Rice-Eccles Stadium, Salt Lake City UT"),
        G("Iowa State","Baylor",             "Sat 12:00 PM","FS1",  "Big 12","McLane Stadium, Waco TX"),
        G("Oklahoma State","Kansas State",   "Sat 1:00 PM", "TNT",  "Big 12","Bill Snyder Family Stadium, Manhattan KS"),
        G("Cincinnati","Houston",            "Sat 3:30 PM", "FOX",  "Big 12","TDECU Stadium, Houston TX"),
        G("UCF","Kansas",                    "Sat 3:45 PM", "ESPN2","Big 12","David Booth Kansas Memorial Stadium, Lawrence KS"),
        G("Colorado","Arizona State",        "Sat 7:30 PM", "ESPN2","Big 12","Mountain America Stadium, Tempe AZ"),
        G("West Virginia","Texas Tech",      "Sat 9:30 PM", "ESPN", "Big 12","Jones AT&T Stadium, Lubbock TX"),
        # — Saturday, Nov 7 — Big Ten —
        G("UCLA","Minnesota",                "Sat 12:00 PM","FOX",  "Big Ten","Huntington Bank Stadium, Minneapolis MN"),
        G("Maryland","Purdue",               "Sat 12:30 PM","BTN",  "Big Ten","Ross-Ade Stadium, West Lafayette IN"),
        G("Oregon","Ohio State",             "Sat 3:30 PM", "CBS",  "Big Ten","Ohio Stadium, Columbus OH"),
        G("Penn State","Washington",         "Sat 3:30 PM", "FS1",  "Big Ten","Husky Stadium, Seattle WA"),
        G("Rutgers","Wisconsin",             "Sat 4:15 PM", "BTN",  "Big Ten","Camp Randall Stadium, Madison WI"),
        G("Iowa","Northwestern",             "Sat 7:30 PM", "FOX",  "Big Ten","Ryan Field, Evanston IL"),
        G("Michigan State","Michigan",       "Sat 7:30 PM", "Peacock","Big Ten","Michigan Stadium, Ann Arbor MI"),
        # — Saturday, Nov 7 — Conference USA —
        G("Delaware","Kennesaw State",       "Sat 3:00 PM", "ESPN+","CUSA","Five Stripes Stadium, Kennesaw GA","FCS"),
        G("Western Kentucky","Middle Tennessee","Sat 3:30 PM","ESPN+","CUSA","Floyd Stadium, Murfreesboro TN"),
        G("Missouri State","FIU",            "Sat 4:00 PM", "ESPN+","CUSA","FIU Stadium, Miami FL","FCS"),
        G("Sam Houston","Jacksonville State","Sat 7:00 PM", "CBSSN","CUSA","Burgess-Snow Field, Jacksonville AL"),
        G("Liberty","New Mexico State",      "Sat 8:00 PM", "ESPNU","CUSA","Aggie Memorial Stadium, Las Cruces NM"),
        # — Saturday, Nov 7 — Mountain West —
        G("Northern Illinois","San Jose State","Sat 4:00 PM","MW+", "Mountain West","CEFCU Stadium, San Jose CA"),
        G("Boise State","Colorado State",    "Sat 6:00 PM", "USA",  "Mountain West","Canvas Stadium, Fort Collins CO"),
        G("Hawaii","UTEP",                   "Sat 9:30 PM", "FS1",  "Mountain West","Sun Bowl, El Paso TX"),
        G("Wyoming","UNLV",                  "Sat 10:30 PM","CBSSN","Mountain West","Allegiant Stadium, Las Vegas NV"),
        # — Saturday, Nov 7 — Pac-12 —
        G("Fresno State","Utah State",       "Sat 9:30 PM", "USA",  "Pac-12","Maverik Stadium, Logan UT"),
        G("Texas State","Oregon State",      "Sat 10:30 PM","CW",   "Pac-12","Reser Stadium, Corvallis OR"),
        # — Saturday, Nov 7 — SEC —
        G("Texas","Missouri",                "Sat 12:00 PM","ESPN", "SEC","Memorial Stadium, Columbia MO"),
        G("Arkansas","Auburn",               "Sat 12:45 PM","SECN", "SEC","Jordan-Hare Stadium, Auburn AL"),
        G("Texas A&M","South Carolina",      "Sat 3:00 PM", "ESPN", "SEC","Williams-Brice Stadium, Columbia SC"),
        G("Alabama","LSU",                   "Sat 3:30 PM", "ABC",  "SEC","Tiger Stadium, Baton Rouge LA"),
        G("Vanderbilt","Mississippi State",  "Sat 4:15 PM", "SECN", "SEC","Davis Wade Stadium, Starkville MS"),
        G("Kentucky","Tennessee",            "Sat 6:15 PM", "ESPN", "SEC","Neyland Stadium, Knoxville TN"),
        G("Georgia","Ole Miss",              "Sat 7:30 PM", "ABC",  "SEC","Vaught-Hemingway Stadium, Oxford MS"),
        G("Oklahoma","Florida",              "Sat 7:45 PM", "SECN", "SEC","Ben Hill Griffin Stadium, Gainesville FL"),
        # — Saturday, Nov 7 — Sun Belt —
        G("Old Dominion","Coastal Carolina", "Sat 1:00 PM", "ESPN+","Sun Belt","Brooks Stadium, Conway SC"),
        G("Georgia State","Appalachian State","Sat 2:30 PM","ESPN+","Sun Belt","Kidd Brewer Stadium, Boone NC"),
        G("UL Monroe","Arkansas State",      "Sat 3:00 PM", "ESPN+","Sun Belt","Centennial Bank Stadium, Jonesboro AR"),
        G("Marshall","Georgia Southern",     "Sat 3:30 PM", "ESPN+","Sun Belt","Allen E. Paulson Stadium, Statesboro GA"),
        G("Louisiana Tech","Troy",           "Sat 4:00 PM", "ESPN+","Sun Belt","Veterans Memorial Stadium, Troy AL"),
        G("South Alabama","Louisiana",       "Sat 5:00 PM", "ESPN+","Sun Belt","Cajun Field, Lafayette LA"),
        G("North Dakota St","South Dakota St","4:00 PM","ESPN+","MVFC","Fargodome, Fargo ND","FCS"),
        G("Weber State","Montana",        "3:00 PM","ESPN+","Big Sky","Washington-Grizzly Stadium, Missoula MT","FCS"),
        G("Chattanooga","Mercer",         "6:00 PM","ESPN+","SoCon","Five Star Stadium, Macon GA","FCS"),
        G("Ferris State","Northwood",     "1:00 PM","—","GLIAC","Bennett Sports Complex, Midland MI","D-II"),
        G("Mount Union","Ohio Dominican", "1:00 PM","—","OAC","Fortress Obetz, Columbus OH","D-III"),
        G("North Central","Augustana SD", "—","—","CCIW","—","D-III"),
    ],
    11: [  # Week 11 — Nov 12-15
        G("Georgia","Alabama",            "3:30 PM","CBS","SEC","Bryant-Denny Stadium"),
        G("Oregon","Ohio State",          "7:30 PM","FOX","Big Ten","Ohio Stadium"),
        G("Texas","Ole Miss",             "7:30 PM","ESPN","SEC","Darrell K Royal Stadium"),
        G("Michigan","Northwestern",      "12:00 PM","BTN","Big Ten","Michigan Stadium"),
        G("Notre Dame","Wake Forest",     "3:30 PM","NBC","ACC","Notre Dame Stadium"),
        G("Penn State","Rutgers",         "3:30 PM","BTN","Big Ten","Beaver Stadium"),
        G("Tennessee","Georgia",          "3:30 PM","ABC","SEC","Sanford Stadium"),
        G("TCU","Texas Tech",             "7:00 PM","ESPN2","Big 12","Amon G. Carter Stadium"),
        G("Boise State","Wyoming",        "8:00 PM","FS1","Pac-12","Jonah Field, Laramie WY"),
        G("Coastal Carolina","Louisiana Tech","5:00 PM","ESPN+","Sun Belt","Joe Aillet Stadium, Ruston LA"),
        G("North Dakota St","Murray State","4:00 PM","ESPN+","MVFC","Roy Stewart Stadium, Murray KY","FCS"),
        G("Montana State","Idaho",        "3:00 PM","ESPN+","Big Sky","Kibbie Dome, Moscow ID","FCS"),
        G("Sacramento St","Eastern Washington","3:00 PM","ESPN+","Big Sky","Roos Field, Cheney WA","FCS"),
        G("Delaware","Maine",             "3:30 PM","ESPN+","CAA","Alfond Stadium, Orono ME","FCS"),
        G("Ferris State","Grand Valley St","1:00 PM","—","GLIAC","Lubbers Stadium, Allendale MI","D-II"),
        G("Delta State","West Alabama",   "2:00 PM","—","GSC","UWA Foley Stadium, Livingston AL","D-II"),
        G("Mount Union","Case Western",   "1:00 PM","—","OAC","DiSanto Field, Cleveland OH","D-III"),
        G("North Central","Wheaton IL",   "1:00 PM","—","CCIW","Anderson Athletic Complex, Wheaton IL","D-III"),
    ],
    12: [  # Week 12 — Nov 19-22
        G("Texas","Georgia",              "7:30 PM","ESPN","SEC","Darrell K Royal Stadium"),
        G("Ohio State","Indiana",         "12:00 PM","BTN","Big Ten","Ohio Stadium"),
        G("Alabama","Auburn",             "2:30 PM","CBS","SEC","Jordan-Hare Stadium"),
        G("Michigan","Ohio State",        "12:00 PM","FOX","Big Ten","Michigan Stadium"),
        G("Oregon","Washington",          "8:30 PM","ESPN","Big Ten","Autzen Stadium"),
        G("Notre Dame","Stanford",        "7:30 PM","NBC","ACC","Notre Dame Stadium"),
        G("LSU","Florida",                "3:30 PM","ESPN","SEC","Tiger Stadium"),
        G("Iowa","Minnesota",             "12:00 PM","BTN","Big Ten","Kinnick Stadium"),
        G("Clemson","South Carolina",     "7:30 PM","ESPN","ACC","Williams-Brice Stadium, Columbia SC"),
        G("TCU","West Virginia",          "3:30 PM","ESPN2","Big 12","Amon G. Carter Stadium"),
        G("Coastal Carolina","Georgia State","3:00 PM","ESPN+","Sun Belt","Georgia State Stadium, Atlanta GA"),
        G("North Dakota St","Illinois State","4:00 PM","ESPN+","MVFC","Hancock Stadium, Normal IL","FCS"),
        G("Montana State","Cal Poly",     "3:00 PM","ESPN+","Big Sky","Spanos Stadium, San Luis Obispo CA","FCS"),
        G("Weber State","Southern Utah",  "1:00 PM","ESPN+","Big Sky","Stewart Stadium, Ogden UT","FCS"),
        G("Delaware","Rhode Island",      "3:30 PM","ESPN+","CAA","Meade Stadium, Kingston RI","FCS"),
        G("Ferris State","Findlay",       "1:00 PM","—","GLIAC","Donnell Stadium, Findlay OH","D-II"),
        G("Mount Union","Wilmington",     "1:00 PM","—","OAC","Alumni Stadium, Wilmington OH","D-III"),
        G("North Central","Concordia Chicago","1:00 PM","—","CCIW","Figi Field, River Forest IL","D-III"),
        G("Wisconsin-Whitewater","UW-Stevens Point","1:00 PM","—","WIAC","Goerke Field, Stevens Point WI","D-III"),
    ],
    13: [  # Rivalry Week — Nov 26-29
        G("Michigan","Ohio State",        "12:00 PM","FOX","Big Ten","Ohio Stadium, Columbus OH"),
        G("Alabama","Auburn",             "2:30 PM","CBS","SEC","Jordan-Hare Stadium, Auburn AL"),
        G("Georgia","Georgia Tech",       "12:00 PM","ABC","SEC","Bobby Dodd Stadium, Atlanta GA"),
        G("Ole Miss","Mississippi St",    "7:00 PM","ESPN","SEC","Davis Wade Stadium, Starkville MS"),
        G("Texas","Texas A&M",            "7:30 PM","ABC","SEC","Kyle Field, College Station TX"),
        G("Oregon","Oregon State",        "5:00 PM","FOX","Big Ten","Reser Stadium, Corvallis OR"),
        G("Notre Dame","USC",             "7:30 PM","NBC","Big Ten","Notre Dame Stadium"),
        G("Penn State","Michigan State",  "12:00 PM","BTN","Big Ten","Beaver Stadium"),
        G("Iowa","Nebraska",              "2:30 PM","BTN","Big Ten","Memorial Stadium, Lincoln NE"),
        G("Washington","Washington St",   "4:00 PM","FS1","Big Ten","Husky Stadium, Seattle WA"),
        G("Kansas","Kansas State",        "2:30 PM","ESPN2","Big 12","Bill Snyder Family Stadium"),
        G("Clemson","South Carolina",     "7:30 PM","ESPN","ACC","Williams-Brice Stadium"),
        G("Florida","Florida State",      "7:30 PM","ABC","SEC","Ben Hill Griffin Stadium"),
        G("LSU","Texas A&M",              "7:00 PM","ESPN","SEC","Tiger Stadium"),
        G("Boise State","Colorado State", "9:00 PM","FS1","Pac-12","Canvas Stadium, Fort Collins CO"),
        G("App State","Georgia Southern", "3:30 PM","ESPN+","Sun Belt","Paulson Stadium, Statesboro GA"),
        G("North Dakota St","South Dakota","4:00 PM","ESPN+","MVFC","DakotaDome, Vermillion SD","FCS"),
        G("Montana","Montana State",      "12:00 PM","ESPN+","Big Sky","Montana State University, Bozeman MT","FCS"),
        G("Ferris State","Grand Valley St","1:00 PM","—","GLIAC","Lubbers Stadium, Allendale MI","D-II"),
        G("Mount Union","Ohio Northern",  "1:00 PM","—","OAC","Dial-Roberson Stadium, Ada OH","D-III"),
        G("North Central","Wheaton IL",   "1:00 PM","—","CCIW","Anderson Athletic Complex, Wheaton IL","D-III"),
        G("Wisconsin-Whitewater","UW-Eau Claire","1:00 PM","—","WIAC","Carson Park, Eau Claire WI","D-III"),
    ],
    14: [  # Conference Championships — Dec 4-5, 2026
        # ── Friday, Dec 4 ──
        G("Jacksonville State","Liberty","6:00 PM","CBSSN","CUSA","Williams Stadium, Lynchburg VA"),
        G("Louisiana Tech","Georgia Southern","7:00 PM","ESPN","Sun Belt","Allen E. Paulson Stadium, Statesboro GA"),
        G("Texas Tech","Utah","8:00 PM","ABC","Big 12","AT&T Stadium, Arlington TX",neutral=True),
        G("San Diego State","Boise State","8:00 PM","CBS","Pac-12","Albertsons Stadium, Boise ID"),
        G("North Dakota St","New Mexico","9:00 PM","FOX","MWC","University Stadium, Albuquerque NM"),
        # ── Saturday, Dec 5 ──
        G("Wake Forest","Miami","12:00 PM","ABC","ACC","Bank of America Stadium, Charlotte NC",neutral=True),
        G("Toledo","Buffalo","12:00 PM","ESPN","MAC","Ford Field, Detroit MI",neutral=True),
        G("Alabama A&M","Prairie View A&M","2:00 PM","ESPN2","SWAC","Panther Stadium, Prairie View TX","FCS"),
        G("Texas","Georgia","4:00 PM","ABC","SEC","Mercedes-Benz Stadium, Atlanta GA",neutral=True),
        G("Indiana","UCLA","8:00 PM","FOX","Big Ten","Lucas Oil Stadium, Indianapolis IN",neutral=True),
        G("North Texas","UTSA","8:00 PM","ABC","AAC","Alamodome, San Antonio TX"),
        # FCS Playoffs
        G("FCS Seed 1","FCS Seed 16","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        G("FCS Seed 2","FCS Seed 15","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        G("FCS Seed 3","FCS Seed 14","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        G("FCS Seed 4","FCS Seed 13","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        # D-II Playoffs
        G("D-II Seed 1","D-II Seed 16","12:00 PM","—","D-II Playoffs","Campus Sites","D-II"),
        G("D-II Seed 2","D-II Seed 15","12:00 PM","—","D-II Playoffs","Campus Sites","D-II"),
        # D-III Playoffs
        G("D-III Seed 1","D-III Seed 32","12:00 PM","—","D-III Playoffs","Campus Sites","D-III"),
        G("D-III Seed 2","D-III Seed 31","12:00 PM","—","D-III Playoffs","Campus Sites","D-III"),
    ],
    15: [  # CFP Round 1 — Dec 18-19, 2026 (campus sites)
        # Fri Dec 18
        G("Indiana","BYU","8:00 PM","ESPN","CFP","LaVell Edwards Stadium, Provo UT"),  # #9 at #8
        # Sat Dec 19
        G("Iowa","Tennessee","12:00 PM","ABC","CFP","Neyland Stadium, Knoxville TN"),  # #11 at #6
        G("Boise State","Texas","3:30 PM","TNT","CFP","Darrell K Royal Stadium, Austin TX"),  # #12 at #5
        G("Texas Tech","Miami","7:30 PM","TNT","CFP","Hard Rock Stadium, Miami FL"),  # #10 at #7
        # FCS Quarterfinals
        G("FCS QF 1","FCS QF 8","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        G("FCS QF 2","FCS QF 7","12:00 PM","ESPN+","FCS Playoffs","Campus Sites","FCS"),
        # D-II Quarterfinals
        G("D-II QF 1","D-II QF 8","12:00 PM","—","D-II Playoffs","Campus Sites","D-II"),
        # D-III Quarterfinals
        G("D-III QF 1","D-III QF 16","12:00 PM","—","D-III Playoffs","Campus Sites","D-III"),
    ],
}

# ── H2H DATABASE ──────────────────────────────────────────────────────────
H2H = {
    ("Alabama","Georgia"):[
        {"date":"Dec 6, 2025","winner":"Georgia","score":"28-7","site":"SEC Champ, Atlanta","note":"Bulldogs dominant — Stockton 3 TDs"},
        {"date":"Sep 27, 2025","winner":"Alabama","score":"24-21","site":"Athens, GA","note":"Tide win in Athens for first time since 2015"},
        {"date":"Sep 28, 2024","winner":"Alabama","score":"41-34","site":"Tuscaloosa, AL","note":"Ryan Williams 75-yd catch, Tide edge Dawgs"},
        {"date":"Dec 2, 2023","winner":"Alabama","score":"27-24","site":"SEC Champ, Atlanta","note":"OT classic — Jalen Milroe leads comeback"},
        {"date":"Sep 24, 2022","winner":"Georgia","score":"26-7","site":"Athens, GA","note":"Bulldogs rout Bama in dominant home win"},
    ],
    ("Ohio State","Michigan"):[
        {"date":"Nov 29, 2025","winner":"Ohio State","score":"21-14","site":"Ann Arbor, MI","note":"Buckeyes end Wolverines 3-game run"},
        {"date":"Nov 30, 2024","winner":"Ohio State","score":"13-10","site":"Columbus, OH","note":"Last-second FG — Buckeyes survive"},
        {"date":"Nov 25, 2023","winner":"Michigan","score":"30-24","site":"Ann Arbor, MI","note":"Wolverines third straight rivalry win"},
        {"date":"Nov 26, 2022","winner":"Michigan","score":"45-23","site":"Columbus, OH","note":"Michigan wins in Columbus first time since 2000"},
        {"date":"Nov 27, 2021","winner":"Michigan","score":"42-27","site":"Ann Arbor, MI","note":"Harbaugh's first rivalry win"},
    ],
    ("Clemson","LSU"):[
        {"date":"Jan 13, 2020","winner":"LSU","score":"42-25","site":"CFP Champ, New Orleans","note":"Joe Burrow's Heisman season capped"},
        {"date":"Aug 31, 2012","winner":"Clemson","score":"25-24","site":"Atlanta (neutral)","note":"Tajh Boyd's late TD — Kickoff Game"},
        {"date":"Sep 3, 1988","winner":"LSU","score":"27-21","site":"Baton Rouge, LA","note":"Season opener classic"},
        {"date":"Sep 7, 1985","winner":"Clemson","score":"20-13","site":"Clemson, SC","note":"Tigers hold Tigers scoreless in 1H"},
        {"date":"Sep 10, 1983","winner":"Clemson","score":"26-6","site":"Clemson, SC","note":"Clemson defense dominant"},
    ],
    ("Texas","Oklahoma"):[
        {"date":"Oct 11, 2025","winner":"Texas","score":"31-10","site":"Cotton Bowl, Dallas","note":"Arch Manning dominant — Texas routs Sooners"},
        {"date":"Oct 12, 2024","winner":"Texas","score":"34-3","site":"Cotton Bowl, Dallas","note":"Longhorns dominant — OU shut out late"},
        {"date":"Oct 7, 2023","winner":"Texas","score":"34-30","site":"Cotton Bowl, Dallas","note":"Quinn Ewers 3 TDs — Horns edge Sooners"},
        {"date":"Oct 8, 2022","winner":"Oklahoma","score":"49-0","site":"Cotton Bowl, Dallas","note":"Dillon Gabriel 4 TDs — Sooners dominate"},
        {"date":"Oct 9, 2021","winner":"Oklahoma","score":"55-48","site":"Cotton Bowl, Dallas","note":"Rattler → Williams OT comeback"},
    ],
    ("Wisconsin","Notre Dame"):[
        {"date":"Sep 25, 2021","winner":"Notre Dame","score":"41-13","site":"Soldier Field, Chicago","note":"Shamrock Series — Irish dominant"},
        {"date":"Sep 27, 2014","winner":"Notre Dame","score":"31-28","site":"Lambeau Field, Green Bay","note":"OT thriller at SAME venue — Irish survive"},
        {"date":"Oct 3, 2011","winner":"Notre Dame","score":"31-21","site":"Notre Dame Stadium","note":"Irish win on opening weekend showcase"},
        {"date":"Sep 26, 2009","winner":"Wisconsin","score":"33-28","site":"Madison, WI","note":"Badgers stun #8 Irish in upset"},
        {"date":"Sep 28, 2006","winner":"Wisconsin","score":"17-14","site":"Madison, WI","note":"PJ Hill 137 yds — Badgers prevail"},
    ],
}

def get_h2h(away, home): return H2H.get((away,home)) or H2H.get((home,away))

# ── API FETCH ──────────────────────────────────────────────────────────────
HEADS = {
    "User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
    "Accept":"application/json","Origin":"https://www.espn.com","Referer":"https://www.espn.com/",
}

@st.cache_data(ttl=120)
def fetch_live(week_num):
    """Load the entire selected calendar week, not only ESPN's current day."""
    from weekly_schedule import load_week
    result = load_week(week_num, requests.get, HEADS)  # daily-query loader v2
    return result

@st.cache_data(ttl=1800, show_spinner=False)
def cached_research(away, home, venue, game_date, pred_key):
    """Cache research per game (30-min TTL). pred_key forces refresh on prediction change."""
    from research_engine import research_game
    try:
        p_snap = smart_predict(away, home, False, 10, allow_baseline=True) or {}
        return research_game(away, home, venue, game_date, p_snap)
    except Exception as exc:
        return {"pvp":[],"pvt":[],"tvt":[],"injuries":{},"inj_notes":[],"weather":{"available":False},"wx_note":"","adj_p":{},"error":str(exc)[:120]}

def research_ml_vote(away: str, home: str) -> dict:
    """
    Run PvP / PvT / TvT matchup analysis and return a vote on ML winner.

    Returns:
      {
        "winner": team_name,   # the team the research favors
        "edge":   float,       # 0–3 pts extra edge to add to that team's raw_edge
        "reason": str,         # short explanation shown in the pick badge
      }
    """
    try:
        from research_engine import get_player_data
        adb = get_player_data(away, team_db=TEAM_DB)
        hdb = get_player_data(home, team_db=TEAM_DB)
        p_snap = smart_predict(away, home, False, 10, allow_baseline=True) or {}

        # ── tally votes: +1 = away wins matchup, -1 = home wins matchup ──
        votes = 0
        reasons = []

        # PvP — QB duel: better passer wins
        a_pass = adb.get("pass_yds", 220)
        h_pass = hdb.get("pass_yds", 220)
        if abs(a_pass - h_pass) >= 25:
            if a_pass > h_pass:
                votes += 1
                reasons.append(f"QB edge: {adb.get('QB',away+' QB')} ({a_pass} pass yds/g)")
            else:
                votes -= 1
                reasons.append(f"QB edge: {hdb.get('QB',home+' QB')} ({h_pass} pass yds/g)")

        # PvP — RB vs pass-rush: rush yards vs sacks allowed
        a_rush = adb.get("rush_yds", 145)
        h_rush = hdb.get("rush_yds", 145)
        h_sacks = hdb.get("sacks_per_game", 2.0)
        a_sacks = adb.get("sacks_per_game", 2.0)
        # away RB vs home D pressure
        away_rush_wins = a_rush > 160 and h_sacks < 2.2
        home_rush_wins = h_rush > 160 and a_sacks < 2.2
        if away_rush_wins and not home_rush_wins:
            votes += 1
            reasons.append(f"Ground game: {adb.get('RB',away+' RB')} ({a_rush} rush yds/g)")
        elif home_rush_wins and not away_rush_wins:
            votes -= 1
            reasons.append(f"Ground game: {hdb.get('RB',home+' RB')} ({h_rush} rush yds/g)")

        # PvT — QB vs opposing D-rank
        a_def = adb.get("def_rank", 40)
        h_def = hdb.get("def_rank", 40)
        # lower def_rank = better defense
        if a_pass > 260 and h_def > 30:       # away QB exploits weak home D
            votes += 1
            reasons.append(f"PvT: {adb.get('QB',away+' QB')} vs #{h_def} ranked D")
        elif h_pass > 260 and a_def > 30:      # home QB exploits weak away D
            votes -= 1
            reasons.append(f"PvT: {hdb.get('QB',home+' QB')} vs #{a_def} ranked D")

        # TvT — PPG comparison
        a_ppg = adb.get("points_per_game", 25)
        h_ppg = hdb.get("points_per_game", 25)
        if abs(a_ppg - h_ppg) >= 5:
            if a_ppg > h_ppg:
                votes += 1
                reasons.append(f"Scoring: {away} {a_ppg} PPG vs {home} {h_ppg} PPG")
            else:
                votes -= 1
                reasons.append(f"Scoring: {home} {h_ppg} PPG vs {away} {a_ppg} PPG")

        # TvT — turnover margin
        a_to = adb.get("to_per_game", 1.5)
        h_to = hdb.get("to_per_game", 1.5)
        if abs(a_to - h_to) >= 0.4:
            if a_to < h_to:   # away turns it over less
                votes += 1
                reasons.append(f"Turnover edge: {away} ({a_to:.1f} TO/g vs {h_to:.1f})")
            else:
                votes -= 1
                reasons.append(f"Turnover edge: {home} ({h_to:.1f} TO/g vs {a_to:.1f})")

        # Convert vote total → edge pts (max ±3 pts nudge)
        # Each clean vote = 0.7 pts; capped at 3
        edge = min(3.0, abs(votes) * 0.7)
        winner = away if votes > 0 else (home if votes < 0 else None)

        # Trim reasons to top 2
        top_reasons = reasons[:2]
        reason_str = " · ".join(top_reasons) if top_reasons else "Matchups even"

        return {"winner": winner, "edge": edge, "votes": votes, "reason": reason_str}
    except Exception as exc:
        return {"winner": None, "edge": 0.0, "votes": 0, "reason": str(exc)[:80]}

# ── SIDEBAR ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.info("Hard Rock Florida • ESPN schedule • No sportsbook API key required")
    st.markdown("### 📅 2026-27 Season")
    now=datetime.datetime.now()
    st.markdown("<div style='font-size:.62rem;color:#64748b;line-height:2;margin-top:4px'>"
                "<b style='color:#94a3b8'>D-II/D-III Start</b> Aug 27, 2026<br>"
                "<b style='color:#94a3b8'>FCS Starts</b> Aug 27, 2026<br>"
                "<b style='color:#94a3b8'>FBS Week 0</b> Aug 29, 2026<br>"
                "<b style='color:#94a3b8'>Conf. Championships</b> Dec 5–6<br>"
                "<b style='color:#94a3b8'>CFP First Round</b> Dec 12<br>"
                "<b style='color:#94a3b8'>D-II Championship</b> Dec 19, McKinney TX<br>"
                "<b style='color:#94a3b8'>CFP National Champ</b><br>"
                "&nbsp;Jan 25, 2027 · Allegiant Stadium, LV<br>"
                "<b style='color:#94a3b8'>D-III Stagg Bowl</b><br>"
                "&nbsp;Jan 9, 2027 · Salem Stadium, VA</div>",unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 📊 SP+ Prediction Engine")
    st.markdown("<div style='font-size:.6rem;color:#64748b;line-height:1.9'>"
                "• SP+ rating differential<br>• Off/Def rank matchup<br>"
                "• Home field +2.5 pts<br>• Coaching adjustment<br>"
                "• Week-of-season drift<br>• ATS trend weighting</div>",unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 🏅 AP Top 10")
    for team,rank in sorted(AP_RANKS.items(),key=lambda x:x[1])[:10]:
        db=get_db(team)
        sp=db[0] if db else "—"
        st.markdown(f"<span style='font-size:.66rem;color:#94a3b8'>#"+str(rank)+" "+team
                    +f" <span style='color:#38bdf8;font-size:.58rem'>SP+{sp}</span></span>",unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 🎯 Grade Legend")
    st.markdown("<div style='font-size:.68rem;line-height:2.1;color:#94a3b8'>"
                "<span style='background:#166534;color:#4ade80;border-radius:50%;padding:1px 7px;font-weight:900'>A+</span> Model ≥85<br>"
                "<span style='background:#14532d;color:#86efac;border-radius:50%;padding:1px 8px;font-weight:900'>A</span> Model ≥72<br>"
                "<span style='background:#1e3a5f;color:#60a5fa;border-radius:50%;padding:1px 8px;font-weight:900'>B</span> Model ≥58<br>"
                "<span style='background:#3b2300;color:#fb923c;border-radius:50%;padding:1px 8px;font-weight:900'>C</span> Toss-up</div>",unsafe_allow_html=True)

# ── HEADER ────────────────────────────────────────────────────────────────
now=datetime.datetime.now()
st.markdown(
    "<div class='hdr'><div class='brand'>NCAAF<sup>+</sup></div>"
    "<div><div style='font-size:.6rem;color:#c8a800;font-weight:700;letter-spacing:1px'>HARD ROCK FLORIDA — LISTED MATCHUPS</div>"
    "<div style='font-size:.54rem;color:#4b5e78;text-transform:uppercase;letter-spacing:1px;margin-top:2px'>"
    "FBS · FCS · D-II · D-III · SP+ Smart Predictions · Weeks 0–15</div></div>"
    "<div style='display:inline-flex;align-items:center;gap:4px;background:#0a1f0a;border:1px solid #166534;"
    "border-radius:20px;padding:3px 9px;font-size:.56rem;color:#22c55e;font-weight:700;margin-left:10px'>"
    "<span style='width:5px;height:5px;background:#22c55e;border-radius:50%;display:inline-block'></span>SCHEDULE</div>"
    "<div style='margin-left:auto;text-align:right'>"
    "<div style='font-size:.7rem;color:#f59e0b;font-weight:700'>"+now.strftime("%m/%d/%Y")+"</div>"
    "<div style='font-size:.54rem;color:#4b5e78;margin-top:2px'>CFP Champ · Jan 25, 2027 · Allegiant Stadium, Las Vegas</div>"
    "</div></div>",unsafe_allow_html=True)

# ── WEEK SELECTOR ─────────────────────────────────────────────────────────
WEEK_LABELS={
    0:"Week 0 — Aug 29 (Season Opener)",1:"Week 1 — Sep 3–7 (Labor Day)",
    2:"Week 2 — Sep 10–13",3:"Week 3 — Sep 17–20",4:"Week 4 — Sep 24–27",
    5:"Week 5 — Oct 1–4",6:"Week 6 — Oct 8–11 (Red River)",7:"Week 7 — Oct 15–17",
    8:"Week 8 — Oct 22–24",9:"Week 9 — Oct 29–Nov 1",10:"Week 10 — Nov 5–8",
    11:"Week 11 — Nov 12–15",12:"Week 12 — Nov 19–22",
    13:"Week 13 — Nov 26–29 (Rivalry Week)",14:"Week 14 — Dec 5–6 (Conf. Champs)",
    15:"Week 15 — Dec 12+ (CFP & Playoffs)",
}

def cur_week():
    today=datetime.date.today()
    sched=[(0,datetime.date(2026,8,27)),(1,datetime.date(2026,9,3)),(2,datetime.date(2026,9,10)),
           (3,datetime.date(2026,9,17)),(4,datetime.date(2026,9,24)),(5,datetime.date(2026,10,1)),
           (6,datetime.date(2026,10,8)),(7,datetime.date(2026,10,15)),(8,datetime.date(2026,10,22)),
           (9,datetime.date(2026,10,29)),(10,datetime.date(2026,11,5)),(11,datetime.date(2026,11,12)),
           (12,datetime.date(2026,11,19)),(13,datetime.date(2026,11,26)),(14,datetime.date(2026,12,3)),
           (15,datetime.date(2026,12,10))]
    cur=0
    for wk,start in sched:
        if today>=start: cur=wk
        else: break
    return cur

c1,c2,c3,c4 = st.columns([3,2,2,2])
week_num = c1.selectbox("Week",list(range(16)),index=cur_week(),
    format_func=lambda w:WEEK_LABELS.get(w,f"Week {w}"),label_visibility="collapsed")
ou_f     = c2.selectbox("O/U",["All O/U","OVER","UNDER"],label_visibility="collapsed")
grade_f  = c3.selectbox("Grade",["All Grades","A+ Only","A & Above","B & Above"],label_visibility="collapsed")
div_f    = c4.selectbox("Division",["All","FBS","FCS","D-II","D-III"],label_visibility="collapsed")

# ── LOAD SCHEDULE — Static PRIMARY, Live API for score updates ─────────────
# Static schedule is always complete and reliable
static_games = SCHEDULE.get(week_num, [])
if st.button("Refresh schedule"):
    fetch_live.clear()

# Fetch real sportsbook lines (HardRock Bet / DraftKings) if API key provided
live_odds_map = {}
odds_src = ""
# Try live API to get real-time scores (runs in background, doesn't block)
live_score_map = {}
api_src = "Built-in"
using_live = False
_err = None
live_games, live_fcs_games = [], []
try:
    with st.spinner("🔄 Checking for live scores..."):
        live_games, live_fcs_games, _src, _err = fetch_live(week_num)
    if live_games or live_fcs_games:
        using_live = True
        api_src = "ESPN weekly schedule"
        # Build score lookup from live data
        for lg in live_games + live_fcs_games:
            key = lg["away"]+"@"+lg["home"]
            live_score_map[key] = {
                "away_score": lg.get("away_score",""),
                "home_score": lg.get("home_score",""),
                "status": lg.get("status","scheduled"),
                "away_rec": lg.get("away_rec",""),
                "home_rec": lg.get("home_rec",""),
            }
except Exception as exc:
    _err = "Schedule loader error: " + type(exc).__name__

# Use ESPN live data if available, otherwise fall back to built-in SCHEDULE
if using_live:
    all_games = [dict(g) for g in live_games + live_fcs_games]
    all_games.sort(key=lambda g: g.get("kickoff", "9999"))
    # If ESPN returned games but none match our prediction DB, fall back to SCHEDULE
    if all_games and not any(
        smart_predict(g["away"], g["home"], False, week_num, allow_baseline=True)
        for g in all_games[:3]
    ):
        all_games = [dict(g) for g in SCHEDULE.get(week_num, [])]
        api_src = "Built-in schedule (ESPN names unmatched)"
        using_live = False
else:
    # Fall back to static schedule — always shows the correct slate
    all_games = [dict(g) for g in SCHEDULE.get(week_num, [])]
    api_src = "Built-in schedule"

# Overlay live scores onto static games
for g in all_games:
    key = g["away"]+"@"+g["home"]
    if key in live_score_map:
        g.update(live_score_map[key])

# Split by division
DIV_ORDER = ["FBS","FCS","D-II","D-III"]
div_games = {d:[g for g in all_games if g.get("div","FBS")==d] for d in DIV_ORDER}

# ── CACHED PREDICTIONS ────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def all_preds(week_num):
    preds={}
    model_version = 3  # Invalidate predictions after name and score corrections.
    for g in SCHEDULE.get(week_num,[]):
        if "TBD" not in g["away"] and "TBD" not in g["home"] and "CFP" not in g["away"] and "Seed" not in g["away"]:
            preds[g["away"]+"@"+g["home"]]=smart_predict(g["away"],g["home"],g.get("neutral",False),week_num)
    return preds

pred_cache = all_preds(week_num)
from injury_model import apply_injuries
from fbs_ratings import predict as predict_fbs, DATA as FBS_RATING_DATA
from kickoff_import import load_import
imported_injuries, kickoff_snapshot = load_import(all_games)
import pandas as pd
with st.expander("Injury inputs · recalculate predictions"):
    st.caption("College injury report import / manual entry; no automatic live feed. Enter Team, Player, Unit (Offense/Defense), Status (Out/Doubtful/Questionable/Probable/Active), assumed Impact points (0–10), Source and Checked UTC (ISO timestamp). Status weights: 100/75/50/10/0%. Offense reduces own points; defense increases opponent points. These are scenario assumptions, not calibrated probabilities. Inputs expire after 24 hours and last for this session.")
    injury_report_source = st.selectbox("Injury report source", ["Kickoff Status", "RotoWire"])
    injury_source_url = "https://kickoffstatus.com/" if injury_report_source == "Kickoff Status" else "https://www.rotowire.com/cfootball/injury-report.php"
    st.markdown("[Open " + injury_report_source + " college football injury report](" + injury_source_url + ")")
    st.caption("Kickoff Status covers FBS conference availability reports. Pending / no report is unknown, not healthy. Its times are Pacific; enter Checked UTC in UTC. Keep unofficial injury notes separate from official availability reports.")
    st.caption("An hourly GitHub check refreshes the public Kickoff Status game reports and commits the snapshot when statuses change. The check runs at the top of each hour; GitHub may queue scheduled jobs.")
    st.caption("These reports provide availability, not announced starters. OUT means the report says no; Available/Probable means eligible or expected, not confirmed in the starting lineup. No report means unknown.")
    st.caption("You can still import a CSV for a manual report update. Review report dates; a download time is not the report update time.")
    rw_upload = st.file_uploader("Import injury-report CSV",type=["csv"],key="rotowire_csv")
    injury_columns = ["Team","Player","Unit","Status","Impact points","Source","Checked UTC"]
    injury_seed = pd.DataFrame(imported_injuries).reindex(columns=injury_columns) if injury_report_source == "Kickoff Status" and imported_injuries else pd.DataFrame(columns=injury_columns)
    st.info("Kickoff Status latest changed snapshot " + kickoff_snapshot["imported_at"] + ". " + str(len(imported_injuries)) + " player rows matched this slate. Imported point impacts start at 0: review player roles and enter an assumed impact to change predictions. Report timestamps are preserved; no-report games are not considered healthy.")
    if rw_upload is not None:
        try:
            imported = pd.read_csv(rw_upload)
            imported.columns = [str(c).strip() for c in imported.columns]
            aliases = {"Name":"Player","Position":"Pos","Updated":"Checked UTC","Updated UTC":"Checked UTC"}
            imported = imported.rename(columns={k:v for k,v in aliases.items() if v not in imported.columns})
            if not {"Team","Player","Status"}.issubset(imported.columns):
                st.warning("CSV needs Team, Player and Status columns. Add Unit, Impact points and Checked UTC before applying.")
            else:
                for col in injury_columns:
                    if col not in imported.columns: imported[col] = ""
                imported["Source"] = injury_report_source + " · " + injury_source_url
                teams = sorted({g["away"] for g in all_games}|{g["home"] for g in all_games})
                def imported_team(value):
                    value = str(value).strip()
                    candidates = [team for team in teams if team.casefold()==value.casefold() or team.casefold().startswith(value.casefold()+" ")]
                    return candidates[0] if len(candidates)==1 else value
                imported["Team"] = imported["Team"].map(imported_team)
                imported["Status"] = imported["Status"].astype(str).str.strip().str.title()
                injury_seed = imported[injury_columns].fillna("")
                st.info("Review imported rows: choose exact scheduled team names, Offense/Defense, status, assumed point impact and the report check time. Blank or stale values are not applied.")
        except (ValueError, UnicodeDecodeError, pd.errors.ParserError):
            st.warning("Could not read this CSV. No imported injuries were applied.")
    injury_inputs = st.data_editor(injury_seed,num_rows="dynamic",key="injury_inputs_"+injury_report_source+"_"+(rw_upload.name if rw_upload else "manual"),use_container_width=True)
    st.caption("Checked UTC example: "+datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")+". Invalid, unsourced or stale rows are ignored.")
injury_rows = [row for row in injury_inputs.to_dict("records") if pd.notna(pd.to_numeric(row.get("Impact points"), errors="coerce")) and float(row["Impact points"]) > 0]


def get_pred(away, home, neutral=False):
    key=away+"@"+home
    if "TBD" in away or "TBD" in home or "CFP" in away or "Seed" in away:
        return None
    p = pred_cache.get(key) or smart_predict(away, home, neutral, week_num)
    if p is None:
        p = smart_predict(away, home, neutral, week_num, allow_baseline=True)
        p.update(mlC=-1, spC=-1, ttC=-1,
                 txt="Limited-data baseline only: missing team ratings were replaced with generic inputs. Moneyline, spread and total below are illustrative estimates; not rated recommendations or Hard Rock Florida lines.",
                 pos=["Baseline estimates shown"], neg=["Missing team ratings", "PASS — not a rated recommendation"], mv="Limited data", sp_p=0)
    # Overlay real sportsbook lines (HardRock Bet) when available
    lo = live_odds_map.get(key)
    if lo and p:
        p = dict(p)
        if lo.get("ml_away") is not None:
            p["ml_away"] = lo["ml_away"]
        if lo.get("ml_home") is not None:
            p["ml_home"] = lo["ml_home"]
        if lo.get("sp_away") is not None:
            p["sp_away"] = lo["sp_away"]
            p["sp_home"] = lo.get("sp_home", -lo["sp_away"])
        if lo.get("total") is not None:
            p["total"] = lo["total"]
        p["odds_src"] = lo.get("bookmaker","Live")
    game = next((g for g in all_games if g["away"] == away and g["home"] == home), None)
    if p and game and game.get("div") == "FBS":
        p = predict_fbs(p, away, home, neutral)
    return apply_injuries(p, away, home, injury_rows) if p else None

st.caption("Model grades use built-in ratings, not verified current sportsbook prices. Moneyline grades are capped below A+; spread and total grades are capped at B pending validation. Missing ratings produce PASS with explicitly labeled generic baseline estimates.")

# ── STATS ─────────────────────────────────────────────────────────────────
valid_preds=[get_pred(g["away"],g["home"],g.get("neutral",False)) for g in all_games]
valid_preds=[p for p in valid_preds if p]
overs=sum(1 for p in valid_preds if p["ou"]=="OVER")
avg_t=f"{sum(p['total'] for p in valid_preds)/len(valid_preds):.1f}" if valid_preds else "—"
sharp_c=sum(1 for p in valid_preds if "Sharp" in p["mv"])
ap_c=sum(1 for p in valid_preds if grade(p["mlC"])[0]=="A+")
if odds_src:
    src_html = "<span class='src-badge src-live'>🎲 HardRock Bet Lines</span>"
elif using_live:
    src_html = "<span class='src-badge src-live'>● ESPN Live</span>"
else:
    src_html = "<span class='src-badge src-static'>Schedule unavailable</span>"

fbs_ct=len(div_games["FBS"]); fcs_ct=len(div_games["FCS"])
d2_ct=len(div_games["D-II"]); d3_ct=len(div_games["D-III"])
total_ct=fbs_ct+fcs_ct+d2_ct+d3_ct

st.markdown(
    "<div class='stats-row'>"
    f"<div class='stat-box'><div class='stat-n' style='color:#c8a800'>{WEEK_LABELS[week_num].split(' — ')[0]}</div><div class='stat-l'>{src_html}</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#f59e0b'>{total_ct}</div><div class='stat-l'>Total Games</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#f59e0b'>{fbs_ct}</div><div class='stat-l'>FBS</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#38bdf8'>{fcs_ct}</div><div class='stat-l'>FCS</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#4ade80'>{d2_ct}</div><div class='stat-l'>D-II</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#c084fc'>{d3_ct}</div><div class='stat-l'>D-III</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#38bdf8'>{overs}</div><div class='stat-l'>Overs</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#f472b6'>{len(valid_preds)-overs}</div><div class='stat-l'>Unders</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#c084fc'>{avg_t}</div><div class='stat-l'>Avg O/U</div></div>"
    f"<div class='stat-box'><div class='stat-n' style='color:#4ade80'>{ap_c}</div><div class='stat-l'>A+ Picks</div></div>"
    "</div>", unsafe_allow_html=True)

st.caption("FBS predictions use all 138 CollegeFootballRatings teams: source updated Oct 30, 2026, 5:14 AM ET, through 572 games. Saved snapshot, not live. FCS uses the legacy model; the two scales are not blended.")
st.subheader("Strongest rated moneyline leans")
lean_rows = []
for game in all_games:
    if game.get("status") not in ("scheduled", "STATUS_SCHEDULED"):
        continue
    prediction = get_pred(game["away"], game["home"], game.get("neutral", False))
    if prediction and prediction["mlC"] >= 58:
        lean_rows.append({"Game": game["away"] + " at " + game["home"],
                          "Kickoff (ET)": game["time"],
                          "Moneyline lean": game["away"] if prediction["fa"] else game["home"],
                          "Grade": grade(prediction["mlC"])[0],
                          "Model score /100": prediction["mlC"]})
lean_rows.sort(key=lambda row: row["Model score /100"], reverse=True)
if lean_rows:
    st.dataframe(lean_rows[:10], hide_index=True, use_container_width=True)
else:
    st.info("No upcoming games have sufficient model data for a rated lean.")

# ── RENDER ────────────────────────────────────────────────────────────────
DIV_COLORS={"FBS":"#f59e0b","FCS":"#38bdf8","D-II":"#4ade80","D-III":"#c084fc"}
DIV_LABELS_FULL={"FBS":"Football Bowl Subdivision","FCS":"Football Championship Subdivision",
                 "D-II":"NCAA Division II","D-III":"NCAA Division III"}

def kickoff_key(game):
    try:
        kickoff = datetime.datetime.fromisoformat(game["kickoff"].replace("Z", "+00:00"))
        if kickoff.tzinfo is None:
            kickoff = kickoff.replace(tzinfo=datetime.timezone.utc)
        return kickoff.astimezone(datetime.timezone.utc)
    except (KeyError, ValueError, TypeError):
        return datetime.datetime.max.replace(tzinfo=datetime.timezone.utc)

DIV_COLORS["All"] = "#f59e0b"
DIV_LABELS_FULL["All"] = "All divisions · earliest kickoff first"

def game_key_factors(game, prediction):
    factors = []
    away_data, home_data = get_db(game["away"]), get_db(game["home"])
    if prediction.get("rating_source") == "CollegeFootballRatings":
        ar, hr = prediction["rating_away"], prediction["rating_home"]
        factors.append("CollegeFootballRatings snapshot Oct 30, 2026: " + game["away"] + " " + str(ar["rating"]) + " (#" + str(ar["rank"]) + "); " + game["home"] + " " + str(hr["rating"]) + " (#" + str(hr["rank"]) + ")")
        factors.append("Adjusted offense / defense points: " + str(ar["offense"]) + "/" + str(ar["defense"]) + " away; " + str(hr["offense"]) + "/" + str(hr["defense"]) + " home. Separate FBS model; not SP+ or a current betting line.")
    elif away_data is not None and home_data is not None:
        gap = home_data[0] - away_data[0]
        leader = game["home"] if gap > 0 else game["away"]
        factors.append("Built-in rating matchup: " + (leader + " +" + str(round(abs(gap), 1)) if gap else "Even ratings") + " (not a live ranking)")
        factors.append("Offense / defense ranks (built-in): " + game["away"] + " " + str(away_data[1]) + "/" + str(away_data[2]) + "; " + game["home"] + " " + str(home_data[1]) + "/" + str(home_data[2]))
    else:
        missing = [team for team, data in [(game["away"], away_data), (game["home"], home_data)] if data is None]
        factors.append("Missing team ratings: " + ", ".join(missing) + ". Generic baseline estimates; PASS.")
    factors.append("Venue: neutral field, no home-field adjustment" if game.get("neutral") else "Venue: " + game["home"] + " at home; model assumes +2.8 points")
    factors.append("ESPN records: " + game["away"] + " " + game.get("away_rec", "unavailable") + "; " + game["home"] + " " + game.get("home_rec", "unavailable") + " (context only)")
    text = prediction.get("txt", "")
    if text.startswith("INJURY SCENARIO:"):
        factors.append(text.split(". ", 1)[0] + ". User-entered assumptions applied; see analysis for detail.")
    else:
        factors.append("Injuries: no current sourced inputs applied; availability unverified.")
    import_rows = [row for row in imported_injuries if row["Team"] in (game["away"], game["home"])]
    if import_rows:
        for team in (game["away"], game["home"]):
            team_rows = [row for row in import_rows if row["Team"] == team]
            if team_rows:
                counts = {}
                for report_row in team_rows: counts[report_row["Status"]] = counts.get(report_row["Status"], 0) + 1
                factors.append("Kickoff Status imported · " + team + ": " + ", ".join(str(count)+" "+status for status, count in sorted(counts.items())) + ". Snapshot only; verify latest report.")
            else:
                factors.append("Kickoff Status · " + team + ": no published player rows imported; availability unknown.")
    else:
        factors.append("Kickoff Status: no published player rows imported for this matchup; pending or outside FBS report coverage, not an all-clear.")
    factors.append("Price check: model lines are estimates, not current Hard Rock Florida prices.")
    return factors

def render_div(div):
    games = all_games if div == "All" else div_games.get(div, [])
    if not games: return
    if div_f != "All" and div != div_f: return

    filtered = []
    for g in games:
        if "TBD" in g["away"] or "Seed" in g["away"] or "CFP" in g["away"]: continue
        p = get_pred(g["away"], g["home"], g.get("neutral",False))
        if not p:
            if grade_f == "All Grades" and ou_f == "All O/U":
                st.info(g["away"] + " at " + g["home"] + " · " + g["time"] + " ET · PASS — missing team ratings")
            continue
        if ou_f != "All O/U" and p["ou"] != ou_f: continue
        mlG,_ = grade(p["mlC"])
        if grade_f == "A+ Only" and mlG != "A+": continue
        if grade_f == "A & Above" and mlG not in ("A+","A"): continue
        if grade_f == "B & Above" and mlG == "C": continue
        filtered.append((g,p))
    if not filtered: return

    col = DIV_COLORS[div]
    st.markdown(
        f"<div class='div-hdr' style='border-top-color:{col}'>"
        f"<span class='div-tag' style='background:{col}18;color:{col};border:1px solid {col}44'>{div}</span>"
        f"<span style='font-size:.56rem;color:#64748b'>{DIV_LABELS_FULL[div]}</span>"
        f"<span style='font-size:.54rem;color:#4b5e78;margin-left:auto'>{len(filtered)} games</span></div>",
        unsafe_allow_html=True)

    # ── Group by DAY then TIME SLOT ──────────────────────────────────
    from collections import OrderedDict as _OD
    _sorted = sorted(filtered, key=lambda x: kickoff_key(x[0]))
    _by_day = _OD()
    for _g,_p in _sorted:
        try:
            from zoneinfo import ZoneInfo
            _d = kickoff_key(_g).astimezone(ZoneInfo("America/New_York")).strftime("%A · %b %d")
        except (ValueError, OverflowError):
            _d = _day_label(_g["time"])
        _s = _time_slot(_g["time"])
        _by_day.setdefault(_d, _OD()).setdefault(_s, []).append((_g,_p))

    for _dn, _slots in _by_day.items():
        _dtot = sum(len(v) for v in _slots.values())
        st.markdown(
            "<div class='day-hdr'>"
            "<span class='day-name'>📅 "+_dn+"</span>"
            "<span class='day-ct'>"+str(_dtot)+" games</span></div>",
            unsafe_allow_html=True)
        for _sn, _sg in _slots.items():
            st.markdown(
                "<div class='slot-hdr'>"
                "<span class='slot-time'>"+_sn+"</span>"
                "<span class='slot-ct'>"+str(len(_sg))+" games</span></div>",
                unsafe_allow_html=True)
            for g,p in _sg:
                wpa=round(p["away_wp"]*100); wph=100-wpa

                # ── Research vote: PvP / PvT / TvT nudge on ML ───────────
                rv = research_ml_vote(g["away"], g["home"])
                rv_winner = rv.get("winner")    # team name or None
                rv_edge   = rv.get("edge", 0.0) # pts extra for that team
                rv_reason = rv.get("reason","")
                rv_votes  = rv.get("votes", 0)

                # Re-derive win probs with research nudge applied
                import math as _math
                _a_wp_raw = p.get("away_wp", 0.5)
                _h_wp_raw = p.get("home_wp", 0.5)
                if rv_winner == g["away"] and rv_edge > 0:
                    # convert edge pts to logit nudge (same k=0.13 as smart_predict)
                    _nudge = rv_edge * 0.13
                    _raw_logit = _math.log(_a_wp_raw / max(0.001, 1 - _a_wp_raw))
                    _new_awp = 1 / (1 + _math.exp(-(_raw_logit + _nudge)))
                    _new_hwp = 1 - _new_awp
                elif rv_winner == g["home"] and rv_edge > 0:
                    _nudge = rv_edge * 0.13
                    _raw_logit = _math.log(_h_wp_raw / max(0.001, 1 - _h_wp_raw))
                    _new_hwp = 1 / (1 + _math.exp(-(_raw_logit + _nudge)))
                    _new_awp = 1 - _new_hwp
                else:
                    _new_awp, _new_hwp = _a_wp_raw, _h_wp_raw

                # Recompute ML from adjusted WPs
                def _wp2ml(wp):
                    if wp >= 0.999: return -9999
                    if wp <= 0.001: return 9999
                    if wp > 0.5:
                        return -round((wp / (1 - wp)) * 110 / 10) * 10
                    else:
                        return round(((1 - wp) / wp) * 110 / 10) * 10

                _fa_adj = _new_awp >= _new_hwp  # True = away favored after research
                _ml_away_adj = _wp2ml(_new_awp)
                _ml_home_adj = _wp2ml(_new_hwp)
                wpa=round(_new_awp*100); wph=100-wpa

                fa=_fa_adj; fnm=g["away"] if fa else g["home"]; dnm=g["home"] if fa else g["away"]
                fav_ml=fml(_ml_away_adj if fa else _ml_home_adj)
                dog_ml=fml(_ml_home_adj if fa else _ml_away_adj)
                fav_sp=fsp(p["sp_away"] if fa else p["sp_home"])
                mlG,mlC=grade(p["mlC"]); spG,spC=grade(p["spC"]); ttG,ttC=grade(p["ttC"])
                ou_cls="over-c" if p["ou"]=="OVER" else "under-c"
                mv_cls="mv-s" if "Sharp" in p["mv"] else("mv-p" if "Public" in p["mv"] else "mv-n")

                # Research indicator badge (shows in ML box)
                _orig_fa = p["fa"]
                _flipped = (_fa_adj != _orig_fa)
                if rv_winner and rv_edge >= 0.7:
                    _rv_badge = (
                        f"<span style='font-size:.42rem;font-weight:700;"
                        f"color:{'#f59e0b' if _flipped else '#4ade80'};"
                        f"display:block;margin-top:2px'>"
                        f"{'⚡ Research flip → ' if _flipped else '✓ Research confirms '}"
                        f"{rv_winner.split()[-1]}"
                        f"</span>"
                    )
                else:
                    _rv_badge = ""

                # Rankings
                a_rank=g.get("away_rank","") or (str(AP_RANKS[g["away"]]) if g["away"] in AP_RANKS else "")
                h_rank=g.get("home_rank","") or (str(AP_RANKS[g["home"]]) if g["home"] in AP_RANKS else "")
                def cr(r): return r if r and r not in ("","99","0","None") else ""
                a_rank=cr(a_rank); h_rank=cr(h_rank)
                a_rk=f"<span class='rnk'>#{a_rank}</span>" if a_rank else "<span class='rnk-none'></span>"
                h_rk=f"<span class='rnk'>#{h_rank}</span>" if h_rank else "<span class='rnk-none'></span>"

                a_rec=g.get("away_rec","0-0"); h_rec=g.get("home_rec","0-0")
                def rc_html(ov):
                    try: w,l=ov.split("-"); cls="rec-w" if int(w)>int(l) else("rec-l" if int(l)>int(w) else "rec-e")
                    except: cls="rec-e"
                    return f"<span class='{cls}'>{ov}</span>"

                gst=g.get("status","scheduled"); a_sc=g.get("away_score",""); h_sc=g.get("home_score","")
                if gst=="STATUS_FINAL" and a_sc and h_sc:
                    score_p="<span class='score-final'>FINAL: "+g["away"]+" "+a_sc+"–"+h_sc+" "+g["home"]+"</span><br>"
                elif "IN_PROGRESS" in gst and a_sc and h_sc:
                    score_p="<span class='score-live'>● "+g["away"]+" "+a_sc+" – "+h_sc+" "+g["home"]+"</span><br>"
                else: score_p=""

                neut="<span class='ntag'>Neutral</span>" if g.get("neutral") else ""
                conf=g.get("conf",""); conf_p=f"<span style='font-size:.46rem;color:#4b5e78'>{conf}</span>&nbsp;" if conf else ""
                venue=g.get("venue",""); sp_gap_str=f"Rating gap: {p['sp_gap']:.1f}"
                pub_over=int(45+(p["away_wp"] if fa else p["home_wp"])*30)
                wp_a="wp-hot" if wpa>55 else "wp-cold"; wp_h="wp-hot" if wph>55 else "wp-cold"

                row=(
                    "<div class='game-card'><div>"
                    +score_p+
                    "<div class='game-meta'>"+g["time"]+" ET &nbsp;"
                    "<span class='tv-b'>"+g["tv"]+"</span>&nbsp;"
                    +conf_p+neut+"</div>"
                    "<div class='team-row'>"+a_rk
                    +"<span class='tname'>"+g["away"]+"</span>"
                    +rc_html(a_rec)+
                    "<span class='twp "+wp_a+"'>"+str(wpa)+"%</span></div>"
                    "<div class='team-sep'></div>"
                    "<div class='team-row'>"+h_rk
                    +"<span class='tname'>"+g["home"]+"</span>"
                    +rc_html(h_rec)+
                    "<span class='twp "+wp_h+"'>"+str(wph)+"%</span></div>"
                    "</div>"
                    "<div class='odds-box'>"
                    "<div class='odds-lbl'>Model ML · Grade "+mlG
                    +((" <span style='font-size:.42rem;color:#22c55e;font-weight:700'>HardRock</span>") if p.get("odds_src") else "")
                    +"</div>"
                    "<div class='odds-pick fav-c'>"+fnm.split()[-1]+" "+fav_ml+"</div>"
                    "<div class='odds-dog'>"+dnm.split()[-1]+" "+dog_ml+"</div>"
                    "<div class='odds-sm'>"+str(p["pa"])+"–"+str(p["ph"])+"</div>"
                    +_rv_badge+
                    "<div class='odds-sm'>"+("Generic baseline · PASS" if p["mlC"] < 0 else "Matchup-adjusted pick")+"</div></div>"
                    "<div class='odds-box'>"
                    "<div class='odds-lbl'>Spread · Grade "+spG
                    +((" <span style='font-size:.42rem;color:#22c55e;font-weight:700'>Live</span>") if p.get("odds_src") else "")
                    +"</div>"
                    "<div class='odds-pick fav-c'>"+fnm.split()[-1]+" "+fav_sp+"</div>"
                    "<div class='odds-sm'>"+fsp(p["sp_away"])+" / "+fsp(p["sp_home"])+"</div>"
                    "<div class='odds-sm'>"+sp_gap_str+"</div></div>"
                    "<div class='odds-box'>"
                    "<div class='odds-lbl'>Total · Grade "+ttG
                    +((" <span style='font-size:.42rem;color:#22c55e;font-weight:700'>Live</span>") if p.get("odds_src") else "")
                    +"</div>"
                    "<div class='odds-pick "+ou_cls+"'>"+p["ou"]+"</div>"
                    "<div class='odds-sm'>O/U "+str(p["total"])+"</div>"
                    "<div class='odds-sm'>Model estimate</div></div>"
                    "<div class='grade-col'>"
                    "<div class='gbig "+mlC+"'>"+mlG+"</div>"
                    "<div class='g-lbl'>"+("Limited data" if p["mlC"] < 0 else str(p["mlC"])+"/100 model")+"</div>"
                    "<div class='gsm "+spC+"'>"+spG+"</div>"
                    "<div class='gsm "+ttC+"'>"+ttG+"</div>"
                    "</div></div>"
                )

                ai_pos="".join("<span class='kf-p'>✓ "+f+"</span>" for f in p["pos"])
                ai_neg="".join("<span class='kf-n'>✗ "+f+"</span>" for f in p["neg"])

                h2h=get_h2h(g["away"],g["home"]); h2h_section=""
                if h2h:
                    a_wins=sum(1 for m in h2h if m["winner"]==g["away"]); h_wins=len(h2h)-a_wins
                    rec_cls="h2h-away" if a_wins>h_wins else "h2h-home"
                    rows="".join(
                        "<div class='h2h-row'><span class='h2h-date'>"+m["date"]+"</span>"
                        "<span class='h2h-w "+("h2h-away" if m["winner"]==g["away"] else "h2h-home")+"'>"+m["winner"]+"</span>"
                        "<span class='h2h-sc'>"+m["score"]+"</span>"
                        "<span class='h2h-n'>"+m["note"]+"</span></div>" for m in h2h)
                    h2h_section=(
                        "<div class='expand-section' style='margin-top:0'>"
                        "<div class='h2h-title'>Last 5 matchups"
                        "<span class='"+rec_cls+"'>"+g["away"]+" "+str(a_wins)+"–"+str(h_wins)+" "+g["home"]+"</span></div>"
                        +rows+"</div>")

                hp=make_half_preds(g["away"],g["home"],p,week_num)
                h1spG,h1spC=grade(hp["h1_spC"]); h1tG,h1tC=grade(hp["h1_totC"]); h1wG,h1wC=grade(hp["h1_winC"])
                h2spG,h2spC=grade(hp["h2_spC"]); h2tG,h2tC=grade(hp["h2_totC"]); h2wG,h2wC=grade(hp["h2_winC"])
                h1ou_cls="over-c" if hp["h1_ou"]=="OVER" else "under-c"
                h2ou_cls="over-c" if hp["h2_ou"]=="OVER" else "under-c"
                sp_sign="-" if hp["fa"] else "+"

                half_inner=(
                    "<div class='half-inner'>"
                    "<div class='half-section-lbl' style='color:#f59e0b'>1st Half</div>"
                    "<div class='prop-grid'>"
                    "<div class='prop-card'><div class='prop-lbl sp-l'>Spread</div>"
                    "<div class='prop-val fav-c'>"+hp["h1_sp_team"].split()[-1]+" "+sp_sign+str(hp["h1_sp"])+"</div>"
                    "<div class='pbar'><div class='pbar-fill' style='width:"+str(hp["h1_spC"])+"%;"
                    "background:#7c2d12'></div></div>"
                    "<div class='prop-sub'>"+str(hp["h1_spC"])+"% · "+h1spG+"</div></div>"
                    "<div class='prop-card'><div class='prop-lbl tot-l'>Total</div>"
                    "<div class='prop-val "+h1ou_cls+"'>"+hp["h1_ou"]+"</div>"
                    "<div class='prop-sub'>O/U "+str(hp["h1_total"])+"</div>"
                    "<div class='prop-sub'>"+str(hp["h1_totC"])+"% · "+h1tG+"</div></div>"
                    "<div class='prop-card'><div class='prop-lbl win-l'>Winner</div>"
                    "<div class='prop-val fav-c'>"+hp["h1_win"].split()[-1]+"</div>"
                    "<div class='pbar'><div class='pbar-fill' style='width:"+str(hp["h1_winC"])+"%;"
                    "background:#166534'></div></div>"
                    "<div class='prop-sub'>"+str(hp["h1_winC"])+"% · "+h1wG+"</div></div>"
                    "</div>"
                    "<div class='half-section-lbl' style='color:#c084fc;margin-top:8px'>2nd Half</div>"
                    "<div class='prop-grid'>"
                    "<div class='prop-card'><div class='prop-lbl sp-l'>Spread</div>"
                    "<div class='prop-val fav-c'>"+hp["h2_sp_team"].split()[-1]+" "+sp_sign+str(hp["h2_sp"])+"</div>"
                    "<div class='pbar'><div class='pbar-fill' style='width:"+str(hp["h2_spC"])+"%;"
                    "background:#7c2d12'></div></div>"
                    "<div class='prop-sub'>"+str(hp["h2_spC"])+"% · "+h2spG+"</div></div>"
                    "<div class='prop-card'><div class='prop-lbl tot-l'>Total</div>"
                    "<div class='prop-val "+h2ou_cls+"'>"+hp["h2_ou"]+"</div>"
                    "<div class='prop-sub'>O/U "+str(hp["h2_total"])+"</div>"
                    "<div class='prop-sub'>"+str(hp["h2_totC"])+"% · "+h2tG+"</div></div>"
                    "<div class='prop-card'><div class='prop-lbl win-l'>Winner</div>"
                    "<div class='prop-val fav-c'>"+hp["h2_win"].split()[-1]+"</div>"
                    "<div class='pbar'><div class='pbar-fill' style='width:"+str(hp["h2_winC"])+"%;"
                    "background:#166534'></div></div>"
                    "<div class='prop-sub'>"+str(hp["h2_winC"])+"% · "+h2wG+"</div></div>"
                    "</div></div>"
                )

                full_card=(
                    "<details>"
                    "<summary>"+g["away"]+" vs "+g["home"]+" &nbsp;▾ "+venue[:50]+"</summary>"
                    "<div class='expand-inner'>"
                    "<div class='expand-section'>"
                    "<div class='expand-lbl'>SP+ Analysis</div>"
                    "<div class='ai-txt'>"+p["txt"]+"</div>"
                    "<div class='kf-row'>"+ai_pos+ai_neg+"</div>"
                    "</div>"
                    +(h2h_section if h2h_section else
                      "<div class='expand-section'><div class='expand-lbl'>No H2H data</div>"
                      "<div class='ai-txt' style='color:#334155'>First meeting or insufficient history.</div></div>")
                    +"</div>"
                    +half_inner
                    +"</details>"
                )

                st.markdown(row+full_card, unsafe_allow_html=True)

render_div(div_f)

if not any(div_games.values()) and not _err:
    st.info("ESPN returned no fixtures for the selected calendar week.")

st.markdown("<div style='height:30px'></div>",unsafe_allow_html=True)
