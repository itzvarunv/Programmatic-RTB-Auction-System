import random

def algorithm(name, ceil, dsp_memories, credits, niche, income, user_id):
    if credits[name] <= 0:
        return 0.0
    bot_profile = dsp_memories[name]
    w1 = bot_profile["w1"]
    income_weight = bot_profile["income_calibrations"].get(income, 1.0)
    niche_weight = bot_profile["niche_calibrations"].get(niche, 1.0)
    repeat_multiplier = bot_profile["repeat_user_multiplier"]
    inc_stats = bot_profile["income_stats"].get(income, {"won": 0, "hits": 0})
    nch_stats = bot_profile["niche_stats"].get(niche, {"won": 0, "hits": 0})
    user_appearance_count = bot_profile["user_stats"].get(user_id, 0)
    bot_profile["w1"] = w1
    if bot_profile["global_wins"] > 0:
        skip_density = (bot_profile["global_skips"] / bot_profile["global_wins"]) * 100
        if skip_density > 60:
            w1 = round(max(0.2, w1 - 0.04), 3)
    if bot_profile["consecutive_losses"] >= 5:
        w1 = round(min(3.0, w1 + 0.05), 3)
    if bot_profile["global_wins"] > 0:
        skip_density = (bot_profile["global_skips"] / bot_profile["global_wins"]) * 100
        if skip_density > 60:
            w1 = round(max(0.2, w1 - 0.04), 3)
    if bot_profile["consecutive_losses"] >= 5:
        w1 = round(min(3.0, w1 + 0.05), 3)
    w2 = min(1.0, w1 + 0.15)
    streak = bot_profile.get("consecutive_wins", 0)
    if streak >= 2:
        progressive_penalty = round(0.01 * (streak ** 1.5), 3)
        progressive_squeeze = round(0.02 * (streak ** 1.3), 3)
        w2 = max(w1, w2 - progressive_squeeze)
        w1 = round(max(0.15, w1 - progressive_penalty), 3)
    if inc_stats["won"] > 0:
        income_density = (inc_stats["hits"] / (inc_stats["won"] + 5)) * 100
        if income_density > 45:
            bot_profile["income_calibrations"][income] = round(income_weight + 0.05, 3)
        elif income_density < 15:
            bot_profile["income_calibrations"][income] = round(max(0.1, income_weight - 0.05), 3)
    if nch_stats["won"] > 0:
        niche_density = (nch_stats["hits"] / (nch_stats["won"] + 5)) * 100
        if niche_density > 45:
            bot_profile["niche_calibrations"][niche] = round(niche_weight + 0.05, 3)
        elif niche_density < 15:
            bot_profile["niche_calibrations"][niche] = round(max(0.05, niche_weight - 0.05), 3)
    if user_appearance_count > 1:
        bot_profile["repeat_user_multiplier"] = round(min(2.5, repeat_multiplier + 0.02), 3)
    elif user_appearance_count == 1:
        bot_profile["repeat_user_multiplier"] = round(max(0.5, repeat_multiplier - 0.01), 3)
    dsp_memories[name] = bot_profile
    if ceil is not None:
        valuation_base = ceil * bot_profile["w1"]
    else:
        predicted_market_base = 35.0
        w2 = min(1.0, w1 + 0.15)
        safe_margin = random.uniform(w1, w2)
        valuation_base = predicted_market_base * safe_margin
    current_income_mod = bot_profile["income_calibrations"].get(income, 1.0)
    current_niche_mod = bot_profile["niche_calibrations"].get(niche, 1.0)
    current_repeat_mod = bot_profile["repeat_user_multiplier"] if user_appearance_count > 0 else 1.0
    final_valuation = valuation_base * current_income_mod * current_niche_mod * current_repeat_mod
    if ceil is not None and final_valuation > ceil:
        overshoot_ratio = final_valuation / ceil
        penalty = 0.08 if overshoot_ratio > 1.5 else 0.04
        w1 = round(max(0.1, w1 - penalty), 3)
        bot_profile["w1"] = w1
        dsp_memories[name] = bot_profile
        final_valuation = ceil
    # Apply 0.85 Bid Shading Margin Protection
    suggested_bid = round(final_valuation * 0.85, 2)
    if suggested_bid > credits[name]:
        print(f"!! [RISK SHUTDOWN] {name} calculated an ideal bid of ${suggested_bid}, but only holds ${credits[name]} remaining! Auto-collapsing to protect memory balance.")
        credits[name] = 0  
        return 0.0         

    return max(0.0, suggested_bid)


def auction(cycle, history, credits, dsp_memories):
    print(f"\n--- AUCTION RUN #{cycle} ---")
    valid_niches = ["Automotive", "Space", "Food", "Fitness", "Finance", "Nature"]
    valid_income_levels = ["High", "Medium", "Low"]
    valid_signals = ["skipped", "hovered", "clicked", "purchased"]
    user_id = input("Enter User ID: ")
    while True:
        print(f"Available Niches: {', '.join(valid_niches)}")
        niche_input = input("Select Ad Niche: ").strip().capitalize()
        if niche_input in valid_niches:
            niche = niche_input
            break
        print("Invalid niche!")
    while True:
        income_input = input("Enter User Income Level (High / Medium / Low): ").strip().capitalize()
        if income_input in valid_income_levels:
            income = income_input
            break
        print("Invalid income choice!")
    while True:
        try:
            floor = float(input("Enter Secret Floor: "))
            if floor >= 0: break
        except ValueError: print("Enter a valid number!")
    if cycle <= 50:
        while True:
            try:
                ceil = float(input("Enter Ceil: "))
                if ceil >= 0: break
            except ValueError: print("Enter a valid number!")
    else:
        ceil = None
        print("Ceil input skipped (Cycle > 50). Bots are bidding blindly.")
    bids = {}
    for dsp_name in credits.keys():
        if credits[dsp_name] <= 0:
            continue
        bid_val = algorithm(dsp_name, ceil, dsp_memories, credits, niche, income, user_id)
        if bid_val > 0 and bid_val <= credits[dsp_name]:
            bids[dsp_name] = bid_val
    print(f"Automatic Market Bids Collected: {bids}")
    valid_bids = {name: bid for name, bid in bids.items() if bid >= floor and bid > 0}
    if not valid_bids:
        print("Result: No bot cleared the floor. Impression Unsold.")
        history.append(["None", user_id, niche, income, 0, "Skipped", floor, ceil])
        # Update consecutive loss counters for everyone since nobody won
        for dsp_name in credits.keys():
            if credits[dsp_name] > 0:
                dsp_memories[dsp_name]["consecutive_losses"] += 1
        return history, credits
    max_bid = max(valid_bids.values())
    top_bidders = [name for name, bid in valid_bids.items() if bid == max_bid]
    if len(top_bidders) > 1:
        winner = min(top_bidders, key=lambda name: dsp_memories[name]["global_wins"])
    else:
        winner = top_bidders[0]
    print(f"Winner Designated: {winner} with a clear price of ${max_bid}")
    while True:
        signal_input = input("Enter User Signal (Skipped / Hovered / Clicked / Purchased): ").strip().lower()
        if signal_input in valid_signals:
            final_signal = signal_input.capitalize()
            break
        print("Invalid choice!")
    credits[winner] = round(credits[winner] - max_bid, 2)
    if credits[winner] <= 0:
        credits[winner] = 0
        print(f"!! ALERT !! {winner} went bankrupt! Memory frozen.")
    hit_increment = 0
    if final_signal in ["Hovered", "Clicked"]:
        hit_increment = 1
    elif final_signal == "Purchased":
        hit_increment = 2  
    for dsp_name in credits.keys():
        if credits[dsp_name] <= 0:
            continue  
        profile = dsp_memories[dsp_name]
        if user_id not in profile["user_stats"]:
            profile["user_stats"][user_id] = 0
        profile["user_stats"][user_id] += 1
        if dsp_name == winner:
            profile["global_wins"] += 1
            profile["consecutive_losses"] = 0  # Reset counter
            profile["consecutive_wins"] = profile.get("consecutive_wins", 0) + 1
            if final_signal == "Skipped":
                profile["global_skips"] += 1
            profile["income_stats"][income]["won"] += 1
            profile["income_stats"][income]["hits"] += hit_increment
            
            profile["niche_stats"][niche]["won"] += 1
            profile["niche_stats"][niche]["hits"] += hit_increment
        else:
            profile["consecutive_losses"] += 1
            profile["consecutive_wins"] = 0
    history.append([winner, user_id, niche, income, max_bid, final_signal, floor, ceil])
    return history, credits

if __name__ == "__main__":
    history = []
    current_cycle = 1

    credits = {
        "Mercedes_Automotive_DSP": 1000.00, "Toyota_Automotive_Challenger": 1000.00,
        "Nike_Fitness_DSP": 1000.00, "SpaceX_Space_DSP": 1000.00,
        "HelloFresh_Food_DSP": 1000.00, "Goldman_Finance_DSP": 1000.00,
        "Chase_Finance_Challenger": 1000.00, "NationalGeographic_Nature_DSP": 1000.00
    }

    # Initialize Pre-Aggregated State Memory Dictionaries
    dsp_memories = {}
    init_data = [
        ("Mercedes_Automotive_DSP", "Automotive", 1.0, 
         {"High": 1.2, "Medium": 1.0, "Low": 0.5, "None": 1.0}, 
         {"Automotive": 1.3, "Space": 0.8, "Food": 0.6, "Fitness": 0.8, "Finance": 1.1, "Nature": 0.7}, 1.05),
        
        ("Toyota_Automotive_Challenger", "Automotive", 1.0, 
         {"High": 0.9, "Medium": 1.2, "Low": 0.9, "None": 1.0}, 
         {"Automotive": 1.2, "Space": 0.7, "Food": 0.9, "Fitness": 0.9, "Finance": 0.8, "Nature": 0.8}, 1.05),
        
        ("Nike_Fitness_DSP", "Fitness", 1.0, 
         {"High": 1.1, "Medium": 1.1, "Low": 0.8, "None": 1.0}, 
         {"Automotive": 0.8, "Space": 0.7, "Food": 1.0, "Fitness": 1.3, "Finance": 0.8, "Nature": 1.0}, 1.05),
        
        ("SpaceX_Space_DSP", "Space", 1.0, 
         {"High": 1.3, "Medium": 0.9, "Low": 0.4, "None": 1.0}, 
         {"Automotive": 0.9, "Space": 1.4, "Food": 0.5, "Fitness": 0.8, "Finance": 1.0, "Nature": 1.0}, 1.05),
        
        ("HelloFresh_Food_DSP", "Food", 1.0, 
         {"High": 1.1, "Medium": 1.1, "Low": 0.8, "None": 1.0}, 
         {"Automotive": 0.7, "Space": 0.6, "Food": 1.3, "Fitness": 1.1, "Finance": 0.7, "Nature": 0.8}, 1.05),
        
        ("Goldman_Finance_DSP", "Finance", 1.0, 
         {"High": 1.4, "Medium": 0.9, "Low": 0.2, "None": 1.0}, 
         {"Automotive": 1.0, "Space": 0.8, "Food": 0.6, "Fitness": 0.7, "Finance": 1.4, "Nature": 0.6}, 1.05),
        
        ("Chase_Finance_Challenger", "Finance", 1.0, 
         {"High": 1.2, "Medium": 1.2, "Low": 0.7, "None": 1.0}, 
         {"Automotive": 0.9, "Space": 0.7, "Food": 0.9, "Fitness": 0.9, "Finance": 1.3, "Nature": 0.8}, 1.05),
        
        ("NationalGeographic_Nature_DSP", "Nature", 1.0, 
         {"High": 1.0, "Medium": 1.1, "Low": 1.0, "None": 1.0}, 
         {"Automotive": 0.8, "Space": 1.1, "Food": 0.9, "Fitness": 0.9, "Finance": 0.7, "Nature": 1.3}, 1.05)
    ]

    for name, niche, w1, inc_cal, nch_cal, rep in init_data:
        dsp_memories[name] = {
            "niche": niche, "w1": w1, "repeat_user_multiplier": rep,
            "global_wins": 0, "global_skips": 0,"consecutive_wins": 0, "consecutive_losses": 0,
            "user_stats": {},
            "income_stats": {k: {"won": 0, "hits": 0} for k in ["High", "Medium", "Low", "None"]},
            "niche_stats": {k: {"won": 0, "hits": 0} for k in ["Automotive", "Space", "Food", "Fitness", "Finance", "Nature"]},
            "income_calibrations": inc_cal, "niche_calibrations": nch_cal
        }

    print("=======================================================================")
    print("     HIGH-PERFORMANCE MULTI-PARAMETER REAL-TIME DSP AD-EXCHANGE")
    print("=======================================================================")
    print("ABOUT THIS SIMULATION:")
    print("1. You control the Ad Exchange House environment variables.")
    print("2. 8 specialized Bots live in the wild, pre-seeded with industry strategies.")
    print("3. Each Bot calculates keyword signal densities independently over history logs.")
    print("4. Parameters (Income, Niche, Repeat User) auto-calibrate in real-time.")
    print("5. Phase 1 (Cycles 1-50): Bots see 'ceil' parameters to balance scaling.")
    print("6. Phase 2 (Cycles > 50): 'ceil' becomes None. Bots bid blindly using their 'w1'.")
    print("7. Internal risk systems force instant memory freezing upon budget collapse.")
    print("=======================================================================\n")

    ch1 = input("Do you want to initialize the market and start bidding? (Press 1 for YES, any other key to EXIT): ").strip()

    if ch1 == "1":
        while any(wallet > 0 for wallet in credits.values()):
            history, credits = auction(current_cycle, history, credits, dsp_memories)
            current_cycle += 1

            if not any(wallet > 0 for wallet in credits.values()):
                print("\n[MARKET NOTICE] All active bidding bots have gone bankrupt!")
                break

            continue_choice = input("\n[CONTROL PANEL] Enter 1 to run next cycle, or press any other key to STOP: ").strip()
            if continue_choice != "1": break

        print("\n=======================================================================")
        print("                 FINAL SIMULATION METRICS REPORT")
        print("=======================================================================")
        for bot, wallet in credits.items():
            print(f"\nProfile Name: {bot} | Budget Remaining: ${wallet:.2f} ({'ACTIVE' if wallet > 0 else 'BANKRUPT'})")
            print(f" -> Anchor (w1):  {dsp_memories[bot]['w1']}")
            print(f" -> Calibrated Income Multipliers:  {dsp_memories[bot]['income_calibrations']}")
            print(f" -> Calibrated Niche Context Knobs: {dsp_memories[bot]['niche_calibrations']}")
            print("." * 80)
