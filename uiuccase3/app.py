#python.exe -m streamlit run app.py
import streamlit as st
import random
from collections import Counter
from itertools import combinations

# Define deck
suits = ['H', 'S', 'D', 'C']
values = list(range(1, 14))  # 1=A, 13=K
deck = [(v, s) for v in values for s in suits]

# Poker hand rankings and multipliers
POKER_HANDS = {
    'Royal Flush': 100,
    'Straight Flush': 60,
    'Four of a Kind': 40,
    'Full House': 20,
    'Flush': 15,
    'Straight': 10,
    'Three of a Kind': 6,
    'Two Pair': 3,
    'Pair': 2,
    'High Card': 1
}

def is_flush(cards):
    suit_counts = Counter(c[1] for c in cards)
    return max(suit_counts.values()) >= 5

def is_straight(cards):
    vals = sorted(set(c[0] for c in cards))
    for i in range(len(vals) - 4):
        if vals[i+4] - vals[i] == 4:
            return True
    # Ace low straight
    if set(vals) >= {1,2,3,4,13}:
        return True
    return False

def is_three_of_a_kind(cards):
    val_counts = Counter(c[0] for c in cards)
    return max(val_counts.values()) >= 3

def evaluate_poker_hand(cards):
    # cards is list of (val, suit)
    # Find best 5-card hand
    best_hand = 'High Card'
    best_value = 0
    for combo in combinations(cards, 5):
        hand_type = get_hand_type(combo)
        if POKER_HANDS[hand_type] > POKER_HANDS[best_hand]:
            best_hand = hand_type
            best_value = POKER_HANDS[hand_type] * sum(c[0] for c in combo)
        elif POKER_HANDS[hand_type] == POKER_HANDS[best_hand]:
            new_value = POKER_HANDS[hand_type] * sum(c[0] for c in combo)
            if new_value > best_value:
                best_value = new_value
    return best_value

def get_hand_type(cards):
    vals = [c[0] for c in cards]
    suits_list = [c[1] for c in cards]
    val_counts = Counter(vals)
    suit_counts = Counter(suits_list)
    
    is_flush = max(suit_counts.values()) == 5
    is_straight = check_straight(vals)
    
    if is_flush and is_straight:
        if set(vals) == {1,10,11,12,13}:
            return 'Royal Flush'
        else:
            return 'Straight Flush'
    elif 4 in val_counts.values():
        return 'Four of a Kind'
    elif 3 in val_counts.values() and 2 in val_counts.values():
        return 'Full House'
    elif is_flush:
        return 'Flush'
    elif is_straight:
        return 'Straight'
    elif 3 in val_counts.values():
        return 'Three of a Kind'
    elif list(val_counts.values()).count(2) == 2:
        return 'Two Pair'
    elif 2 in val_counts.values():
        return 'Pair'
    else:
        return 'High Card'

def check_straight(vals):
    vals = sorted(set(vals))
    for i in range(len(vals) - 4):
        if vals[i+4] - vals[i] == 4:
            return True
    if set(vals) >= {1,2,3,4,13}:
        return True
    return False

# Market functions
def total_sum(hand):
    return sum(c[0] for c in hand)

def range_market(hand):
    vals = [c[0] for c in hand]
    return (max(vals) - min(vals)) * 10

def odd_even_diff(hand):
    odd_sum = sum(hand[i][0] for i in range(0,10,2))  # 0,2,4,6,8 -> pos 1,3,5,7,9
    even_sum = sum(hand[i][0] for i in range(1,10,2))  # 1,3,5,7,9 -> pos 2,4,6,8,10
    return odd_sum - even_sum + 100

def red_black_market(hand):
    red = [c for c in hand if c[1] in ['H','D']]
    black = [c for c in hand if c[1] in ['S','C']]
    num_diff = len(red) - len(black)
    sum_diff = sum(c[0] for c in red) - sum(c[0] for c in black)
    return num_diff * sum_diff

def high_card_weighted(hand):
    high_cards = [c for c in hand if c[0] >= 10]
    h = len(high_cards)
    return 10 * h + sum(c[0] for c in high_cards)

def suit_dominance(hand):
    suit_sums = {}
    for c in hand:
        suit_sums[c[1]] = suit_sums.get(c[1], 0) + c[0]
    suit_counts = Counter(c[1] for c in hand)
    sorted_suits = sorted(suit_counts.items(), key=lambda x: (-x[1], -suit_sums[x[0]]))
    if len(sorted_suits) < 2:
        return suit_sums[sorted_suits[0][0]] * 0
    return suit_sums[sorted_suits[0][0]] * sorted_suits[1][1]

def suit_freq_product(hand):
    suit_counts = Counter(c[1] for c in hand)
    counts = sorted(suit_counts.values(), reverse=True)
    if len(counts) < 3:
        counts += [0] * (3 - len(counts))
    return counts[0] * counts[1] * counts[2] * 10

def median_market(hand):
    vals = sorted(c[0] for c in hand)
    median = (vals[4] + vals[5]) / 2
    return median * 10

def binary_flush(hand):
    return 100 if is_flush(hand) else 0

def binary_straight(hand):
    return 100 if is_straight(hand) else 0

def binary_three_kind(hand):
    return 100 if is_three_of_a_kind(hand) else 0

# Check functions
def check_distinct(hand, num):
    if num is None: return True
    vals = set(c[0] for c in hand)
    return len(vals) == num

def check_sum369(hand, sum_val, suits):
    if sum_val is None: return True
    pos369 = [hand[2], hand[5], hand[8]]
    if sum(c[0] for c in pos369) != sum_val: return False
    if suits and len(suits) == 3:
        if [c[1] for c in pos369] != suits: return False
    return True

def check_highest(hand, val, suit):
    if val is None: return True
    max_val = max(c[0] for c in hand)
    if max_val != val: return False
    if suit and suit != "":
        if not any(c[0] == val and c[1] == suit for c in hand): return False
    return True

def check_least_common_suit_count(hand, count):
    if count is None: return True
    suit_counts = Counter(c[1] for c in hand)
    min_count = min(suit_counts.values())
    return min_count == count

def check_highest_repeated(hand, val):
    if val is None or val == "No repeated": return True
    val_counts = Counter(c[0] for c in hand)
    max_repeated = max((v for v, c in val_counts.items() if c >= 2), default=None)
    if val == "No repeated":
        return max_repeated is None
    return max_repeated == val

def sample_hand(known, unknown_positions, remaining_deck, num_samples=100000):
    hands = []
    for _ in range(num_samples):
        sampled = random.sample(remaining_deck, len(unknown_positions))
        hand = [None] * 10
        for pos, card in known.items():
            hand[pos-1] = card
        for i, pos in enumerate(unknown_positions):
            hand[pos-1] = sampled[i]
        hands.append(hand)
    return hands

def compute_ev(hands, market_func, *args):
    values = [market_func(hand) for hand in hands]
    return sum(values) / len(values)

st.title("UIUC Case 3 - Playing Cards Bayesian Calculator")

tabs = st.tabs(["Round 1", "Round 2", "Round 3", "Round 4", "Round 5"])

with tabs[0]:
    st.header("Round 1")
    private_pos = st.multiselect("Private positions (not 3,6,9)", [1,2,4,5,7,8,10], max_selections=3)
    known = {}
    for pos in private_pos:
        col1, col2 = st.columns(2)
        with col1:
            val = st.selectbox(f"Value for pos {pos}", values, key=f"r1_val_{pos}")
        with col2:
            suit = st.selectbox(f"Suit for pos {pos}", suits, key=f"r1_suit_{pos}")
        known[pos] = (val, suit)
    
    info1 = st.checkbox("Info 1 revealed: distinct values")
    distinct_num = st.number_input("Number of distinct values", 1, 10, value=5, disabled=not info1) if info1 else None
    
    info2 = st.checkbox("Info 2 revealed: sum pos 3,6,9")
    sum369 = st.number_input("Sum of pos 3,6,9", 3, 39, value=20, disabled=not info2) if info2 else None
    if info2:
        col1, col2, col3 = st.columns(3)
        with col1:
            suit3 = st.selectbox("Suit for pos 3", suits + [""], key="r1_suit3")
        with col2:
            suit6 = st.selectbox("Suit for pos 6", suits + [""], key="r1_suit6")
        with col3:
            suit9 = st.selectbox("Suit for pos 9", suits + [""], key="r1_suit9")
        suits369 = [suit3, suit6, suit9] if all(s != "" for s in [suit3, suit6, suit9]) else None
    else:
        suits369 = None
    
    info3 = st.checkbox("Info 3 revealed: highest card")
    high_val = st.number_input("Highest value", 1, 13, value=13, disabled=not info3) if info3 else None
    high_suit = st.selectbox("Suit of highest", suits + [""], disabled=not info3) if info3 else None
    
    if st.button("Compute EV for Round 1"):
        known_cards = set(known.values())
        remaining_deck = [c for c in deck if c not in known_cards]
        unknown_positions = [p for p in range(1,11) if p not in known]
        
        hands = sample_hand(known, unknown_positions, remaining_deck)
        valid_hands = []
        for hand in hands:
            if check_distinct(hand, distinct_num) and check_sum369(hand, sum369, suits369) and check_highest(hand, high_val, high_suit):
                valid_hands.append(hand)
        
        if not valid_hands:
            st.error("No valid hands found with given info.")
        else:
            ev1 = compute_ev(valid_hands, total_sum)
            ev2 = compute_ev(valid_hands, range_market)
            st.write(f"Market 1 EV: {ev1:.2f}")
            st.write(f"Market 2 EV: {ev2:.2f}")

# Similarly for other rounds, with similar pre-checks

with tabs[1]:
    st.header("Round 2")
    private_pos = st.multiselect("Private positions (not 3,6,9)", [1,2,4,5,7,8,10], max_selections=3, key="r2_pos")
    known = {}
    for pos in private_pos:
        col1, col2 = st.columns(2)
        with col1:
            val = st.selectbox(f"Value for pos {pos}", values, key=f"r2_val_{pos}")
        with col2:
            suit = st.selectbox(f"Suit for pos {pos}", suits, key=f"r2_suit_{pos}")
        known[pos] = (val, suit)
    
    info1 = st.checkbox("Info 1 revealed: distinct values", key="r2_info1")
    distinct_num = st.number_input("Number of distinct values", 1, 10, value=5, disabled=not info1, key="r2_distinct") if info1 else None
    
    info2 = st.checkbox("Info 2 revealed: sum pos 3,6,9", key="r2_info2")
    sum369 = st.number_input("Sum of pos 3,6,9", 3, 39, value=20, disabled=not info2, key="r2_sum369") if info2 else None
    if info2:
        col1, col2, col3 = st.columns(3)
        with col1:
            suit3 = st.selectbox("Suit for pos 3", suits + [""], key="r2_suit3")
        with col2:
            suit6 = st.selectbox("Suit for pos 6", suits + [""], key="r2_suit6")
        with col3:
            suit9 = st.selectbox("Suit for pos 9", suits + [""], key="r2_suit9")
        suits369 = [suit3, suit6, suit9] if all(s != "" for s in [suit3, suit6, suit9]) else None
    else:
        suits369 = None
    
    info3 = st.checkbox("Info 3 revealed: highest card", key="r2_info3")
    high_val = st.number_input("Highest value", 1, 13, value=13, disabled=not info3, key="r2_high_val") if info3 else None
    high_suit = st.selectbox("Suit of highest", suits + [""], disabled=not info3, key="r2_high_suit") if info3 else None
    
    if st.button("Compute EV for Round 2", key="r2_compute"):
        known_cards = set(known.values())
        remaining_deck = [c for c in deck if c not in known_cards]
        unknown_positions = [p for p in range(1,11) if p not in known]
        
        hands = sample_hand(known, unknown_positions, remaining_deck)
        valid_hands = []
        for hand in hands:
            if check_distinct(hand, distinct_num) and check_sum369(hand, sum369, suits369) and check_highest(hand, high_val, high_suit):
                valid_hands.append(hand)
        
        if not valid_hands:
            st.error("No valid hands found with given info.")
        else:
            ev1 = compute_ev(valid_hands, total_sum)
            ev2 = compute_ev(valid_hands, odd_even_diff)
            ev3 = compute_ev(valid_hands, red_black_market)
            st.write(f"Market 1 EV: {ev1:.2f}")
            st.write(f"Market 2 EV: {ev2:.2f}")
            st.write(f"Market 3 EV: {ev3:.2f}")

with tabs[2]:
    st.header("Round 3")
    private_pos = st.multiselect("Private positions (not 3,6,9)", [1,2,4,5,7,8,10], max_selections=3, key="r3_pos")
    known = {}
    for pos in private_pos:
        col1, col2 = st.columns(2)
        with col1:
            val = st.selectbox(f"Value for pos {pos}", values, key=f"r3_val_{pos}")
        with col2:
            suit = st.selectbox(f"Suit for pos {pos}", suits, key=f"r3_suit_{pos}")
        known[pos] = (val, suit)
    
    info1 = st.checkbox("Info 1 revealed: distinct values", key="r3_info1")
    distinct_num = st.number_input("Number of distinct values", 1, 10, value=5, disabled=not info1, key="r3_distinct") if info1 else None
    
    info2 = st.checkbox("Info 2 revealed: sum pos 3,6,9", key="r3_info2")
    sum369 = st.number_input("Sum of pos 3,6,9", 3, 39, value=20, disabled=not info2, key="r3_sum369") if info2 else None
    if info2:
        col1, col2, col3 = st.columns(3)
        with col1:
            suit3 = st.selectbox("Suit for pos 3", suits + [""], key="r3_suit3")
        with col2:
            suit6 = st.selectbox("Suit for pos 6", suits + [""], key="r3_suit6")
        with col3:
            suit9 = st.selectbox("Suit for pos 9", suits + [""], key="r3_suit9")
        suits369 = [suit3, suit6, suit9] if all(s != "" for s in [suit3, suit6, suit9]) else None
    else:
        suits369 = None
    
    info3 = st.checkbox("Info 3 revealed: highest card", key="r3_info3")
    high_val = st.number_input("Highest value", 1, 13, value=13, disabled=not info3, key="r3_high_val") if info3 else None
    high_suit = st.selectbox("Suit of highest", suits + [""], disabled=not info3, key="r3_high_suit") if info3 else None
    
    if st.button("Compute EV for Round 3", key="r3_compute"):
        known_cards = set(known.values())
        remaining_deck = [c for c in deck if c not in known_cards]
        unknown_positions = [p for p in range(1,11) if p not in known]
        
        hands = sample_hand(known, unknown_positions, remaining_deck)
        valid_hands = []
        for hand in hands:
            if check_distinct(hand, distinct_num) and check_sum369(hand, sum369, suits369) and check_highest(hand, high_val, high_suit):
                valid_hands.append(hand)
        
        if not valid_hands:
            st.error("No valid hands found with given info.")
        else:
            ev1 = compute_ev(valid_hands, total_sum)
            ev2 = compute_ev(valid_hands, high_card_weighted)
            ev3 = compute_ev(valid_hands, suit_dominance)
            st.write(f"Market 1 EV: {ev1:.2f}")
            st.write(f"Market 2 EV: {ev2:.2f}")
            st.write(f"Market 3 EV: {ev3:.2f}")

with tabs[3]:
    st.header("Round 4")
    private_pos = st.multiselect("Private positions (not 3,6,9)", [1,2,4,5,7,8,10], max_selections=3, key="r4_pos")
    known = {}
    for pos in private_pos:
        col1, col2 = st.columns(2)
        with col1:
            val = st.selectbox(f"Value for pos {pos}", values, key=f"r4_val_{pos}")
        with col2:
            suit = st.selectbox(f"Suit for pos {pos}", suits, key=f"r4_suit_{pos}")
        known[pos] = (val, suit)
    
    info1 = st.checkbox("Info 1 revealed: distinct values", key="r4_info1")
    distinct_num = st.number_input("Number of distinct values", 1, 10, value=5, disabled=not info1, key="r4_distinct") if info1 else None
    
    info2 = st.checkbox("Info 2 revealed: sum pos 3,6,9", key="r4_info2")
    sum369 = st.number_input("Sum of pos 3,6,9", 3, 39, value=20, disabled=not info2, key="r4_sum369") if info2 else None
    if info2:
        col1, col2, col3 = st.columns(3)
        with col1:
            suit3 = st.selectbox("Suit for pos 3", suits + [""], key="r4_suit3")
        with col2:
            suit6 = st.selectbox("Suit for pos 6", suits + [""], key="r4_suit6")
        with col3:
            suit9 = st.selectbox("Suit for pos 9", suits + [""], key="r4_suit9")
        suits369 = [suit3, suit6, suit9] if all(s != "" for s in [suit3, suit6, suit9]) else None
    else:
        suits369 = None
    
    info3 = st.checkbox("Info 3 revealed: highest card", key="r4_info3")
    high_val = st.number_input("Highest value", 1, 13, value=13, disabled=not info3, key="r4_high_val") if info3 else None
    high_suit = st.selectbox("Suit of highest", suits + [""], disabled=not info3, key="r4_high_suit") if info3 else None
    
    if st.button("Compute EV for Round 4", key="r4_compute"):
        known_cards = set(known.values())
        remaining_deck = [c for c in deck if c not in known_cards]
        unknown_positions = [p for p in range(1,11) if p not in known]
        
        hands = sample_hand(known, unknown_positions, remaining_deck)
        valid_hands = []
        for hand in hands:
            if check_distinct(hand, distinct_num) and check_sum369(hand, sum369, suits369) and check_highest(hand, high_val, high_suit):
                valid_hands.append(hand)
        
        if not valid_hands:
            st.error("No valid hands found with given info.")
        else:
            ev1 = compute_ev(valid_hands, total_sum)
            ev2 = compute_ev(valid_hands, suit_freq_product)
            ev3 = compute_ev(valid_hands, median_market)
            st.write(f"Market 1 EV: {ev1:.2f}")
            st.write(f"Market 2 EV: {ev2:.2f}")
            st.write(f"Market 3 EV: {ev3:.2f}")

with tabs[4]:
    st.header("Round 5")
    private_pos = st.multiselect("Private positions (not 3,6,9)", [1,2,4,5,7,8,10], max_selections=3, key="r5_pos")
    known = {}
    for pos in private_pos:
        col1, col2 = st.columns(2)
        with col1:
            val = st.selectbox(f"Value for pos {pos}", values, key=f"r5_val_{pos}")
        with col2:
            suit = st.selectbox(f"Suit for pos {pos}", suits, key=f"r5_suit_{pos}")
        known[pos] = (val, suit)
    
    info1 = st.checkbox("Info 1: distinct values", key="r5_info1")
    distinct_num = st.number_input("Number", 1, 10, value=5, disabled=not info1, key="r5_distinct") if info1 else None
    
    info2 = st.checkbox("Info 2: least common suit count", key="r5_info2")
    least_count = st.number_input("Count", 0, 10, value=1, disabled=not info2, key="r5_least") if info2 else None
    
    info3 = st.checkbox("Info 3: sum pos 3,6,9", key="r5_info3")
    sum369 = st.number_input("Sum", 3, 39, value=20, disabled=not info3, key="r5_sum369") if info3 else None
    if info3:
        col1, col2, col3 = st.columns(3)
        with col1:
            suit3 = st.selectbox("Suit for pos 3", suits + [""], key="r5_suit3")
        with col2:
            suit6 = st.selectbox("Suit for pos 6", suits + [""], key="r5_suit6")
        with col3:
            suit9 = st.selectbox("Suit for pos 9", suits + [""], key="r5_suit9")
        suits369 = [suit3, suit6, suit9] if all(s != "" for s in [suit3, suit6, suit9]) else None
    else:
        suits369 = None
    
    info4 = st.checkbox("Info 4: highest card", key="r5_info4")
    high_val = st.number_input("Value", 1, 13, value=13, disabled=not info4, key="r5_high_val") if info4 else None
    high_suit = st.selectbox("Suit", suits + [""], disabled=not info4, key="r5_high_suit") if info4 else None
    
    info5 = st.checkbox("Info 5: highest repeated value", key="r5_info5")
    repeated_val = st.selectbox("Value or 'No repeated'", [str(i) for i in values] + ["No repeated"], disabled=not info5, key="r5_repeated") if info5 else None
    if repeated_val and repeated_val != "No repeated":
        repeated_val = int(repeated_val)
    
    if st.button("Compute EV for Round 5", key="r5_compute"):
        known_cards = set(known.values())
        remaining_deck = [c for c in deck if c not in known_cards]
        unknown_positions = [p for p in range(1,11) if p not in known]
        
        hands = sample_hand(known, unknown_positions, remaining_deck, 1000)
        valid_hands = []
        for hand in hands:
            if (check_distinct(hand, distinct_num) and 
                check_least_common_suit_count(hand, least_count) and 
                check_sum369(hand, sum369, suits369) and 
                check_highest(hand, high_val, high_suit) and 
                check_highest_repeated(hand, repeated_val)):
                valid_hands.append(hand)
        
        if not valid_hands:
            st.error("No valid hands found with given info.")
        else:
            ev_flush = compute_ev(valid_hands, binary_flush)
            ev_straight = compute_ev(valid_hands, binary_straight)
            ev_three = compute_ev(valid_hands, binary_three_kind)
            ev_poker = compute_ev(valid_hands, evaluate_poker_hand)
            st.write(f"Flush Contract EV: {ev_flush:.2f}")
            st.write(f"Straight Contract EV: {ev_straight:.2f}")
            st.write(f"Three of a Kind Contract EV: {ev_three:.2f}")
            st.write(f"Best Poker Hand EV: {ev_poker:.2f}")