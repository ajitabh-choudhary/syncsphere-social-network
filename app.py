import streamlit as st
import networkx as nx
from pyvis.network import Network
import tempfile
import os

# Set page configuration
st.set_page_config(
    page_title="SyncSphere | Social Network Analyzer",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injected CSS for premium glassmorphic dark theme
st.markdown("""
<style>
    /* Dark Theme Core overrides */
    .stApp {
        background-color: #0a0e17;
        background-image: 
            radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.1) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.08) 0px, transparent 50%),
            radial-gradient(at 50% 100%, rgba(6, 182, 212, 0.05) 0px, transparent 50%);
        color: #f8fafc;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Headers & Text colors */
    h1, h2, h3, h4, h5, h6 {
        color: #f8fafc !important;
        font-weight: 700 !important;
    }
    .stText, p, span, label {
        color: #cbd5e1 !important;
    }
    
    /* Card Container */
    .glass-card {
        background: rgba(16, 22, 38, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Status Badge */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 14px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
    }
    .status-dot.live {
        background-color: #10b981;
        box-shadow: 0 0 8px #10b981;
    }
    .status-dot.empty {
        background-color: #f43f5e;
        box-shadow: 0 0 8px #f43f5e;
    }
    
    /* Metrics Grid */
    .metric-box {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        padding: 12px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #ffffff;
        background: linear-gradient(45deg, #ffffff, #94a3b8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label {
        font-size: 0.7rem;
        color: #64748b !important;
        font-weight: 600;
        text-transform: uppercase;
        margin-top: 4px;
    }
    
    /* Search box styling */
    .stTextInput input {
        background-color: rgba(30, 41, 59, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.07) !important;
        color: #f8fafc !important;
        border-radius: 12px !important;
    }
    .stTextInput input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.25) !important;
    }
    
    /* Buttons custom styling */
    .stButton button {
        background: linear-gradient(135deg, #6366f1, #a855f7) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.2) !important;
        transition: all 0.3s ease !important;
        width: 100%;
    }
    .stButton button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35) !important;
        background: linear-gradient(135deg, #7478ff, #b66eff) !important;
    }
    
    /* Profile details list components */
    .avatar-large {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: linear-gradient(135deg, #6366f1, #a855f7);
        color: #ffffff;
        font-weight: 700;
        font-size: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 15px rgba(99, 102, 241, 0.2);
        margin-right: 15px;
    }
    
    .pill {
        display: inline-block;
        font-size: 0.72rem;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 3px 10px;
        border-radius: 9999px;
        color: #cbd5e1;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .friend-pill {
        display: inline-block;
        font-size: 0.72rem;
        background: rgba(99, 102, 241, 0.07);
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 3px 10px;
        border-radius: 9999px;
        color: #a5b4fc;
        cursor: pointer;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    
    /* Recommendations cards */
    .rec-card {
        padding: 12px;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        margin-bottom: 8px;
    }
    .rec-score {
        font-size: 0.95rem;
        font-weight: 700;
        color: #10b981;
    }
    .degrees-badge {
        font-size: 0.7rem;
        padding: 2px 8px;
        border-radius: 9999px;
        background: rgba(168, 85, 247, 0.12);
        border: 1px solid rgba(168, 85, 247, 0.3);
        color: #a855f7;
    }
</style>
""", unsafe_allow_html=True)

# Pre-defined sample dataset text
SAMPLE_DATASET = """# Profiles
# Format: ID | Name | Age | Occupation | Location | Interests
1 | Alice Smith | 28 | Software Engineer | San Francisco | coding, hiking, photography
2 | Bob Jones | 32 | Product Manager | San Francisco | hiking, cooking, travel
3 | Charlie Brown | 24 | UX Designer | New York | design, photography, music
4 | Diana Prince | 30 | Data Scientist | Seattle | coding, reading, yoga
5 | Ethan Wright | 29 | Marketing Lead | Boston | travel, running, music
6 | Fiona Gallagher | 27 | Nurse | Boston | running, reading, cooking
7 | George Miller | 35 | Chef | New York | cooking, wine, travel
8 | Hannah Abbott | 26 | Writer | Seattle | reading, writing, yoga
9 | Ian Malcolm | 45 | Mathematician | San Francisco | coding, reading, chess
10 | Julia Roberts | 31 | Actress | New York | design, travel, yoga
11 | Kevin Hart | 38 | Comedian | San Francisco | coding, gaming, photography
12 | Laura Croft | 28 | Archaeologist | Chicago | gaming, baking, travel
13 | Mike Tyson | 54 | Boxing Coach | Chicago | baking, chess, running
14 | Nina Simone | 41 | Musician | London | art, travel, photography
15 | Oscar Wilde | 39 | Playwright | London | art, gaming, travel

# Friendships
1 -- 2
1 -- 9
1 -- 11
2 -- 11
9 -- 11
3 -- 7
3 -- 10
7 -- 10
5 -- 6
5 -- 7
6 -- 8
4 -- 8
4 -- 9
8 -- 9
12 -- 13
12 -- 11
13 -- 9
14 -- 15
14 -- 2
15 -- 12"""

# Initialize session states
if 'users' not in st.session_state:
    st.session_state.users = {}
if 'selected_user_id' not in st.session_state:
    st.session_state.selected_user_id = None
if 'highlighted_path' not in st.session_state:
    st.session_state.highlighted_path = None
if 'color_mode' not in st.session_state:
    st.session_state.color_mode = 'default'
if 'physics_enabled' not in st.session_state:
    st.session_state.physics_enabled = True

# Helper functions
def parse_dataset_text(text):
    lines = text.split('\n')
    users = {}
    friendships = []
    
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
            
        if '|' in line:
            parts = line.split('|')
            if len(parts) >= 2:
                uid = parts[0].strip()
                name = parts[1].strip()
                age = int(parts[2].strip()) if len(parts) > 2 and parts[2].strip().isdigit() else 30
                occ = parts[3].strip() if len(parts) > 3 else 'Unknown'
                loc = parts[4].strip() if len(parts) > 4 else 'Unknown'
                
                interests = []
                if len(parts) > 5 and parts[5].strip():
                    interests = [i.strip().lower() for i in parts[5].split(',') if i.strip()]
                    
                if uid and name:
                    users[uid] = {
                        'id': uid,
                        'name': name,
                        'age': age,
                        'occupation': occ,
                        'location': loc,
                        'interests': interests,
                        'friends': set()
                    }
        else:
            # Check for relationship row using common separators
            for sep in ['--', '->', ',', '-']:
                if sep in line:
                    parts = line.split(sep)
                    if len(parts) == 2:
                        id1 = parts[0].strip()
                        id2 = parts[1].strip()
                        if id1 and id2 and ' ' not in id1 and ' ' not in id2:
                            friendships.append((id1, id2))
                            break
                            
    for id1, id2 in friendships:
        # Ensure placeholder nodes exist if profile details are missing
        if id1 not in users:
            users[id1] = {
                'id': id1,
                'name': f"User {id1} (No Profile Data)",
                'age': 30,
                'occupation': 'Unknown',
                'location': 'Unknown',
                'interests': [],
                'friends': set()
            }
        if id2 not in users:
            users[id2] = {
                'id': id2,
                'name': f"User {id2} (No Profile Data)",
                'age': 30,
                'occupation': 'Unknown',
                'location': 'Unknown',
                'interests': [],
                'friends': set()
            }
        users[id1]['friends'].add(id2)
        users[id2]['friends'].add(id1)
        
    return users

def get_nx_graph(users):
    G = nx.Graph()
    for uid, user in users.items():
        G.add_node(uid, **user)
        for friend in user['friends']:
            G.add_edge(uid, friend)
    return G

def get_recommendations(target_id):
    users = st.session_state.users
    target = users[target_id]
    recs = []
    
    for uid, user in users.items():
        if uid == target_id or uid in target['friends']:
            continue
            
        # Mutual friends
        mutuals = target['friends'].intersection(user['friends'])
        mutual_count = len(mutuals)
        
        # Interest Jaccard Similarity
        interest_score = 0.0
        shared_interests = []
        if target['interests'] and user['interests']:
            t_set = set(target['interests'])
            u_set = set(user['interests'])
            intersection = t_set.intersection(u_set)
            union = t_set.union(u_set)
            interest_score = len(intersection) / len(union)
            shared_interests = list(intersection)
            
        # Demographics
        same_loc = target['location'].lower() == user['location'].lower()
        same_occ = target['occupation'].lower() == user['occupation'].lower()
        
        # Scoring weighting
        mutual_weight = min(60, mutual_count * 25)
        interest_weight = interest_score * 30
        loc_weight = 10 if same_loc else 0
        occ_weight = 10 if same_occ else 0
        
        total_score = round(mutual_weight + interest_weight + loc_weight + occ_weight)
        
        if total_score > 0:
            recs.append({
                'id': uid,
                'name': user['name'],
                'score': total_score,
                'mutual_count': mutual_count,
                'mutuals': [users[f]['name'] for f in mutuals],
                'shared_interests': shared_interests,
                'location': user['location']
            })
            
    recs.sort(key=lambda x: x['score'], reverse=True)
    return recs[:4]

# Layout Setup
col_logo, col_badge = st.columns([4, 1])
with col_logo:
    st.markdown("<h1 style='margin-bottom:0;'>🕸️ SyncSphere</h1>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.9rem; color:#64748b !important; margin-top:-5px;'>Social Network Connection Analyzer</p>", unsafe_allow_html=True)
with col_badge:
    is_live = len(st.session_state.users) > 0
    status_class = "live" if is_live else "empty"
    status_lbl = "Network Live" if is_live else "No Network Loaded"
    st.markdown(f"""
    <div style='text-align:right; margin-top:20px;'>
        <div class="status-badge">
            <span class="status-dot {status_class}"></span>
            <span style="color:#ffffff !important;">{status_lbl}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ----------------- SIDEBAR: DATA MANAGEMENT -----------------
with st.sidebar:
    st.markdown("### Data Settings")
    
    # Upload text dataset
    uploaded_file = st.file_uploader("Upload Profile & Friendship .txt dataset", type=["txt"])
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_hash = hash(file_bytes)
        if 'loaded_file_hash' not in st.session_state or st.session_state.loaded_file_hash != file_hash:
            st.session_state.loaded_file_hash = file_hash
            file_content = file_bytes.decode("utf-8")
            st.session_state.users = parse_dataset_text(file_content)
            st.session_state.selected_user_id = None
            st.session_state.highlighted_path = None
            # Clear selectbox states to prevent NodeNotFound trace issues
            if 'path_a' in st.session_state:
                del st.session_state.path_a
            if 'path_b' in st.session_state:
                del st.session_state.path_b
            st.success(f"Parsed {len(st.session_state.users)} profiles successfully!")
        
    # Quick load sample network button
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Load Sample"):
            st.session_state.users = parse_dataset_text(SAMPLE_DATASET)
            st.session_state.selected_user_id = None
            st.session_state.highlighted_path = None
            if 'loaded_file_hash' in st.session_state:
                del st.session_state.loaded_file_hash
            st.success("Sample network loaded!")
    with col2:
        # Download Template Format
        st.download_button(
            label="Download Template",
            data=SAMPLE_DATASET,
            file_name="syncsphere_template.txt",
            mime="text/plain"
        )
        
    if len(st.session_state.users) > 0:
        st.markdown("---")
        st.markdown("### Network Metrics")
        
        # Calculate Graph Metrics via NetworkX
        G = get_nx_graph(st.session_state.users)
        nodes_count = G.number_of_nodes()
        edges_count = G.number_of_edges()
        avg_degree = sum(dict(G.degree()).values()) / nodes_count if nodes_count > 0 else 0
        density = nx.density(G)
        
        st.markdown(f"""
        <div class="stats-grid" style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
            <div class="metric-box">
                <div class="metric-value">{nodes_count}</div>
                <div class="metric-label">Total People</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">{edges_count}</div>
                <div class="metric-label">Friendships</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">{avg_degree:.1f}</div>
                <div class="metric-label">Avg. Connections</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">{density*100:.1f}%</div>
                <div class="metric-label">Density</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Color coding controls
        st.markdown("---")
        st.markdown("### Visualization Tools")
        color_mode = st.selectbox(
            "Color Code Nodes By:",
            options=["default", "location", "occupation"],
            format_func=lambda x: "Single Accent Color" if x == "default" else x.capitalize() + " Groups"
        )
        st.session_state.color_mode = color_mode
        
        physics_check = st.checkbox("Enable Graph Physics", value=st.session_state.physics_enabled)
        st.session_state.physics_enabled = physics_check
        
        # List of Users for Quick Selection
        st.markdown("---")
        st.markdown("### User Roster")
        sorted_users = sorted(st.session_state.users.values(), key=lambda x: x['name'])
        
        # Search Box
        search_q = st.text_input("Search user name:", key="search_user").strip().lower()
        
        for u in sorted_users:
            if search_q and search_q not in u['name'].lower():
                continue
                
            is_selected = st.session_state.selected_user_id == u['id']
            label = f"⭐ {u['name']}" if is_selected else u['name']
            
            # Use buttons to select users
            if st.button(label, key=f"sel_{u['id']}"):
                st.session_state.selected_user_id = u['id']
                st.rerun()

# ----------------- MAIN VIEW -----------------
if len(st.session_state.users) == 0:
    st.markdown("""
    <div class="glass-card" style="text-align:center; padding: 60px 40px; margin-top:30px;">
        <div style="font-size:3rem; margin-bottom:15px;">🕸️</div>
        <h3>Welcome to SyncSphere Social Network Analyzer</h3>
        <p style="max-width:550px; margin: 0 auto 20px auto; color:#64748b !important;">
            Upload a .txt file containing user profiles and relationships to visualize, search, and explore connection recommendations. You can also quickly load our sample network from the sidebar to inspect its features.
        </p>
    </div>
    """, unsafe_allow_html=True)
else:
    G = get_nx_graph(st.session_state.users)
    
    # Grid split 40/60
    col_left, col_right = st.columns([2, 3])
    
    # ----------------- LEFT SIDE: USER DETAILS & PATH EXPLORER -----------------
    with col_left:
        
        # Profile details card (Only if selected)
        if st.session_state.selected_user_id:
            uid = st.session_state.selected_user_id
            user = st.session_state.users[uid]
            
            st.markdown(f"""
            <div class="glass-card">
                <div style="display:flex; align-items:center; margin-bottom:15px;">
                    <div class="avatar-large">{user['name'][0]}</div>
                    <div>
                        <h3 style="margin:0;">{user['name']}</h3>
                        <p style="margin:0; font-size:0.85rem; color:#94a3b8 !important;">
                            {user['age']} yrs • {user['occupation']}
                        </p>
                        <p style="margin:2px 0 0 0; font-size:0.8rem; color:#06b6d4 !important;">
                            📍 {user['location']}
                        </p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            # Interests list
            st.markdown("**Interests:**")
            if not user['interests']:
                st.markdown("<span style='color:#64748b; font-size:0.8rem;'>None listed</span>", unsafe_allow_html=True)
            else:
                pills = "".join([f"<span class='pill'>{i}</span>" for i in user['interests']])
                st.markdown(pills, unsafe_allow_html=True)
                
            # Friends List
            st.markdown(f"**Friends ({len(user['friends'])}):**")
            if not user['friends']:
                st.markdown("<span style='color:#64748b; font-size:0.8rem;'>No connections</span>", unsafe_allow_html=True)
            else:
                friend_pills = ""
                sorted_friends = sorted([st.session_state.users[f] for f in user['friends']], key=lambda x: x['name'])
                
                # Render clickable buttons for friends using streamlit columns
                st.write("Click a friend to view profile:")
                cols = st.columns(4)
                for idx, friend in enumerate(sorted_friends):
                    col_idx = idx % 4
                    with cols[col_idx]:
                        if st.button(friend['name'], key=f"f_pill_{friend['id']}", help=f"View {friend['name']}"):
                            st.session_state.selected_user_id = friend['id']
                            st.rerun()
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Recommendations Card
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h4>Suggested Connections</h4>", unsafe_allow_html=True)
            
            recs = get_recommendations(uid)
            if not recs:
                st.markdown("<p style='font-size:0.75rem; color:#64748b !important;'>No matching suggestions. Populate more locations and interests!</p>", unsafe_allow_html=True)
            else:
                for r in recs:
                    st.markdown(f"""
                    <div class="rec-card">
                        <div style="display:flex; justify-content:between; align-items:center;">
                            <span style="font-weight:600; color:#f8fafc !important;">{r['name']}</span>
                            <span class="rec-score" style="margin-left:auto;">{r['score']}% Match</span>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    details = []
                    if r['mutual_count'] > 0:
                        names = ", ".join(r['mutuals'][:2])
                        extra = f" and {r['mutual_count'] - 2} more" if r['mutual_count'] > 2 else ""
                        details.append(f"{r['mutual_count']} mutual friend(s) ({names}{extra})")
                    if r['shared_interests']:
                        details.append(f"Shares: {', '.join(r['shared_interests'][:2])}")
                    if r['location'].lower() == user['location'].lower():
                        details.append(f"Both live in {r['location']}")
                        
                    st.markdown(f"<p style='font-size:0.7rem; color:#94a3b8 !important; margin: 4px 0 0 0;'>{' • '.join(details)}</p>", unsafe_allow_html=True)
                    
                    if st.button(f"Connect with {r['name']}", key=f"connect_{r['id']}"):
                        st.session_state.selected_user_id = r['id']
                        st.rerun()
                        
            st.markdown("</div>", unsafe_allow_html=True)
            
        else:
            # Welcome Detail Panel placeholder
            st.markdown("""
            <div class="glass-card" style="padding:40px 20px; text-align:center;">
                <h4 style='color:#64748b !important; margin-bottom:5px;'>Profile insights</h4>
                <p style="font-size:0.8rem; color:#64748b !important;">Select a person from the sidebar User Roster list to inspect connections, view match suggestions, and highlight their location/occupation groups.</p>
            </div>
            """, unsafe_allow_html=True)
            
        # Shortest Path Explorer card
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h4>Mutual Connection Path Explorer</h4>", unsafe_allow_html=True)
        
        user_options = sorted([u for u in st.session_state.users.values()], key=lambda x: x['name'])
        user_names = {u['id']: u['name'] for u in user_options}
        
        col_pa, col_pb = st.columns([1, 1])
        with col_pa:
            user_a = st.selectbox("Person A", options=list(user_names.keys()), format_func=lambda x: user_names[x], key="path_a")
        with col_pb:
            user_b = st.selectbox("Person B", options=[k for k in user_names.keys() if k != user_a], format_func=lambda x: user_names[x], key="path_b")
            
        if st.button("Trace Connection Path"):
            if user_a and user_b:
                try:
                    path = nx.shortest_path(G, source=user_a, target=user_b)
                    st.session_state.highlighted_path = path
                except nx.NetworkNoPath:
                    st.session_state.highlighted_path = None
                    st.warning("These users belong to isolated network islands and are disconnected.")
                except nx.NodeNotFound:
                    st.session_state.highlighted_path = None
                    st.error("One of the selected users could not be found in the current network.")
                except Exception as e:
                    st.session_state.highlighted_path = None
                    st.error(f"Error calculating connection path: {e}")
            st.rerun()
            
        # Print path findings
        path = st.session_state.highlighted_path
        if path:
            degrees = len(path) - 1
            lbl = "Direct Connection" if degrees == 1 else ("Mutual Connection" if degrees == 2 else f"{degrees} Degrees")
            
            st.markdown(f"""
            <div style="margin-top:15px; border-top: 1px solid rgba(255,255,255,0.05); padding-top:10px;">
                <div style="display:flex; justify-content:between; align-items:center; margin-bottom:10px;">
                    <span style="font-weight:600;">Trace Results</span>
                    <span class="degrees-badge" style="margin-left:auto;">{lbl}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Clickable path chain
            path_names = [st.session_state.users[uid]['name'] for uid in path]
            st.write(" -> ".join(path_names))
            
            # Common friends breakdown
            friends_a = st.session_state.users[user_a]['friends']
            friends_b = st.session_state.users[user_b]['friends']
            common_friends = friends_a.intersection(friends_b)
            if common_friends:
                common_names = [st.session_state.users[f]['name'] for f in common_friends]
                st.markdown(f"**Shared Mutual Friends:** {', '.join(common_names)}")
                
            if st.button("Clear Traced Path"):
                st.session_state.highlighted_path = None
                st.rerun()
                
        st.markdown("</div>", unsafe_allow_html=True)
        
    # ----------------- RIGHT SIDE: NETWORK VISUALIZATION -----------------
    with col_right:
        st.markdown("### Interactive Connection Graph")
        
        # Color coding allocations
        unique_locs = sorted(list(set(u['location'] for u in st.session_state.users.values())))
        unique_jobs = sorted(list(set(u['occupation'] for u in st.session_state.users.values())))
        
        palette = [
            '#f43f5e', '#ec4899', '#d946ef', '#a855f7', 
            '#8b5cf6', '#6366f1', '#3b82f6', '#0ea5e9', 
            '#06b6d4', '#14b8a6', '#10b981', '#22c55e', 
            '#84cc16', '#eab308', '#f97316'
        ]
        
        loc_colors = {loc: palette[idx % len(palette)] for idx, loc in enumerate(unique_locs)}
        job_colors = {job: palette[idx % len(palette)] for idx, job in enumerate(unique_jobs)}
        
        # Setup Pyvis Network
        net = Network(height="600px", width="100%", bgcolor="#070a11", font_color="#e2e8f0")
        
        sel_id = st.session_state.selected_user_id
        path_ids = st.session_state.highlighted_path
        
        # Color modes and styles configuration
        for node_id in G.nodes:
            u = st.session_state.users[node_id]
            
            # Base category color
            color = '#4f46e5'
            if st.session_state.color_mode == 'location':
                color = loc_colors[u['location']]
            elif st.session_state.color_mode == 'occupation':
                color = job_colors[u['occupation']]
                
            # Highlights
            size = 20 + min(15, len(list(G.neighbors(node_id))) * 2)
            opacity = 1.0
            border_color = color
            
            if sel_id:
                if node_id == sel_id:
                    color = '#d8b4fe' # selected: pale purple
                    border_color = '#a855f7'
                    size = 35
                elif node_id in G.neighbors(sel_id):
                    color = '#22d3ee' # friend: cyan
                    border_color = '#06b6d4'
                    size = 28
                elif path_ids and node_id in path_ids:
                    color = '#f59e0b' # path: amber
                    border_color = '#f59e0b'
                    size = 28
                else:
                    opacity = 0.15 # fade others
            elif path_ids:
                if node_id in path_ids:
                    color = '#f59e0b' # path: amber
                    border_color = '#f59e0b'
                    size = 28
                else:
                    opacity = 0.15 # fade others
                    
            tooltip = f"<b>{u['name']}</b><br>{u['occupation']}<br>{u['location']}<br>Friends: {len(u['friends'])}"
            net.add_node(
                node_id, 
                label=u['name'], 
                title=tooltip, 
                shape='dot', 
                size=size, 
                color=color, 
                borderWidth=2,
                opacity=opacity,
                font={'color': '#f1f5f9', 'face': 'Outfit', 'size': 13}
            )
            
        for u_id, v_id in G.edges:
            # Highlight edge if on active path
            is_path_edge = False
            if path_ids:
                for i in range(len(path_ids) - 1):
                    p1 = path_ids[i]
                    p2 = path_ids[i+1]
                    if (u_id == p1 and v_id == p2) or (u_id == p2 and v_id == p1):
                        is_path_edge = True
                        break
            
            color = 'rgba(255,255,255,0.12)'
            width = 1.5
            opacity = 1.0
            
            if is_path_edge:
                color = '#f59e0b'
                width = 4.0
            elif sel_id:
                if u_id == sel_id or v_id == sel_id:
                    color = 'rgba(34, 211, 238, 0.7)' # Cyan edge
                    width = 2.5
                else:
                    opacity = 0.12 # fade others
            elif path_ids:
                opacity = 0.12 # fade others
                
            net.add_edge(u_id, v_id, color={'color': color, 'opacity': opacity}, width=width)
            
        # Apply physics options
        net.toggle_physics(st.session_state.physics_enabled)
        
        # Configure layout options
        net.set_options("""
        var options = {
          "physics": {
            "barnesHut": {
              "gravitationalConstant": -3000,
              "centralGravity": 0.35,
              "springLength": 120,
              "springConstant": 0.045,
              "damping": 0.09,
              "avoidOverlap": 0.75
            }
          },
          "interaction": {
            "hover": true,
            "tooltipDelay": 200,
            "zoomView": true,
            "dragView": true
          },
          "edges": {
            "smooth": {
              "type": "continuous",
              "roundness": 0.2
            }
          }
        }
        """)
        
        # Generate Pyvis Network HTML inside temp folder and read it to embed
        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                tmp_path = os.path.join(tmp_dir, "network.html")
                net.write_html(tmp_path)
                with open(tmp_path, "r", encoding="utf-8") as f:
                    html_content = f.read()
            st.components.v1.html(html_content, height=600)
        except Exception as e:
            st.error(f"Error rendering connection graph: {e}")
            
        # Show legend panel if color modes are active
        if st.session_state.color_mode != 'default':
            st.markdown("#### Legend")
            legend_html = "<div style='display:flex; flex-wrap:wrap; gap:12px; margin-top:8px;'>"
            color_map = loc_colors if st.session_state.color_mode == 'location' else job_colors
            for key, val in color_map.items():
                legend_html += f"""
                <div style='display:flex; align-items:center; gap:6px; font-size:0.75rem; background:rgba(255,255,255,0.02); padding: 4px 10px; border-radius:9999px; border:1px solid rgba(255,255,255,0.05);'>
                    <span style='width:10px; height:10px; border-radius:50%; background:{val}; display:inline-block;'></span>
                    <span>{key}</span>
                </div>
                """
            legend_html += "</div>"
            st.markdown(legend_html, unsafe_allow_html=True)
            
        if st.button("Reset Graph View"):
            st.session_state.selected_user_id = None
            st.session_state.highlighted_path = None
            st.rerun()
