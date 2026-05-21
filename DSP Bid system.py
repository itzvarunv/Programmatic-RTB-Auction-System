import random

history = []

def bid_creator():
    current_user_id = f"USER_{random.randint(1000, 9999)}"
    income_options = ["Medium", "High", "Low", None]
    income_weights = [0.7, 0.1, 0.1, 0.1]
    current_user_income = random.choices(income_options, weights=income_weights, k=1)[0]
    available_niches = ["Automotive", "Space", "Food", "Fitness", "Finance", "Nature"]
    current_blog_niche = random.choice(available_niches)
    return current_user_id, current_user_income, current_blog_niche

def auction(history, credits, dsp_memories):
    current_user_id, current_user_income, current_blog_niche = bid_creator()
    ceil = random.randint(10, 100)
    floor = int(ceil * random.uniform(0.20, 0.50))
    print("                 AUCTION HOUSE MONITOR")
    print(f"Target User:    {current_user_id}")
    print(f"Income Profile:  {current_user_income}")
    print(f"Reading Niche:   {current_blog_niche}")
    print(f"House Limits:    Ceil: ${ceil} | Secret Floor: ${floor}")
    bids = {}
    for dsp_name in credits.keys():
        if credits[dsp_name] <= 0:
            continue
        bid_amount = algorithm(
            name=dsp_name,
            ceil=ceil,
            history=history,
            dsp_memories=dsp_memories,
            credits=credits,
            current_blog_niche=current_blog_niche,
            current_user_id=current_user_id,
            current_user_income=current_user_income
        )
        if bid_amount > 0 and bid_amount <= credits[dsp_name]:
            bids[dsp_name] = bid_amount     
    print("Raw Responses Received:", bids)
    valid_bids = {name: bid for name, bid in bids.items() if bid >= floor}
    if not valid_bids:
        print("UNSOLD IMPRESSION: No bots crossed the secret floor price. Space left blank.")
        auction_record = [current_blog_niche, 0, ceil, "None"]
        history.append(auction_record)
        print("="*60)
        return history, credits, dsp_memories   
    max_bid = max(valid_bids.values())
    top_bidders = [name for name, bid in valid_bids.items() if bid == max_bid]
    
    if len(top_bidders) > 1:
        print(f"TIE DETECTED! Bots {top_bidders} all bid the maximum: ${max_bid}")
        quality_scores = {name: 0 for name in top_bidders}
        for record in history:
            past_winner = record[3]
            if past_winner in quality_scores:
                quality_scores[past_winner] += 1       
        print(f"Calculated Quality Scores (Past Wins): {quality_scores}")
        max_score = max(quality_scores.values())
        highest_scoring_bidders = [name for name, score in quality_scores.items() if score == max_score]
        winner = random.choice(highest_scoring_bidders)
    else:
        winner = top_bidders[0]
    price_paid = max_bid
    credits[winner] = round(credits[winner] - price_paid, 2)
    auction_record = [current_blog_niche, price_paid, ceil, winner]
    history.append(auction_record)
    user_tracker_dict = dsp_memories[winner]["users"]
    user_tracker_dict[current_user_id] = user_tracker_dict.get(current_user_id, 0) + 1
    print(f"SUCCESSFUL MATCH: {winner} won! Paid: ${price_paid} | Remaining Credits: ${credits[winner]}")
    return history, credits, dsp_memories

def distributor():
    bot_assignments = [
        ("SpaceX_Recruit_DSP", "Space"),
        ("SciFi_Media_DSP", "Space"),
        ("Mercedes_DSP", "Automotive"),
        ("Toyota_DSP", "Automotive"),
        ("Suzuki_DSP", "Automotive"),
        ("Gucci_Luxury_DSP", "Fashion"),
        ("Nike_Fitness_DSP", "Fitness"),
        ("Amex_Finance_DSP", "Finance"),
        ("GreenEarth_DSP", "Nature"),
        ("Global_Retail_Network", "Food") 
    ]
    memory = {}
    credits = {}
    for i in range(10):
        bot_name, niche = bot_assignments[i]
        memory[bot_name] = {
            "niche": niche,
            "weights": [0.6, 0.65],
            "users": {}
        }
        credits[bot_name] = 1000 
    return memory, credits

def algorithm(name, ceil, history, dsp_memories, credits, current_blog_niche, current_user_id, current_user_income):
    if credits[name] <= 0:
        return 0.0  
    assigned_niche = dsp_memories[name]["niche"]
    weight1 = dsp_memories[name]["weights"][0]
    weight2 = dsp_memories[name]["weights"][1]
    matching_past_bids = []
    for record in reversed(history):
        if record[0] == assigned_niche:
            is_win = (record[3] == name)
            matching_past_bids.append(is_win)
        if len(matching_past_bids) == 3:
            break        
    if len(matching_past_bids) == 3:
        if all(matching_past_bids):  
            weight1 = max(0.1, weight1 - 0.05)
            weight2 = max(0.2, weight2 - 0.05)
        elif not any(matching_past_bids): 
            weight1 = min(0.9, weight1 + 0.05)
            weight2 = min(0.99, weight2 + 0.05)            
    dsp_memories[name]["weights"][0] = round(weight1, 2)
    dsp_memories[name]["weights"][1] = round(weight2, 2)
    base_bid = ceil * random.uniform(weight1, weight2)
    if current_blog_niche == assigned_niche or name == "Global_Retail_Network":
        niche_multiplier = 1.2 
    else:
        niche_multiplier = 0.7   
    if current_user_income == "High":
        income_multiplier = 1.3
    elif current_user_income == "Low":
        income_multiplier = 0.7
    else:
        income_multiplier = 1.0    
    if current_user_id in dsp_memories[name]["users"]:
        retargeting_multiplier = 1.1 
    else:
        retargeting_multiplier = 1.0  
    expected_value = base_bid * niche_multiplier * income_multiplier * retargeting_multiplier
    final_bid = round(expected_value * 0.85, 2)
    if final_bid > credits[name]:
        return 0.0
        
    return final_bid

if __name__ == "__main__":
    print("      PROGRAMMATIC ADVERTISING REAL-TIME BIDDING (RTB) ENVIRONMENT")
    print("What we are doing:")
    print(" This architecture simulates a dynamic, closed-loop advertising exchange.")
    print(" Every cycle, a new user profile arrives with specific demographic features.")
    print(" 10 automated Demand-Side Platforms (DSPs) evaluate the contextual niche,")
    print(" recent win rates, and spending capability to bid on the content placement.")
    print(" Market parameters adjust dynamically to balance budget allocations.")
    start_choice = input("\nPress [1] to initialize the simulation or [Any Key] to exit: ").strip()
    if start_choice == "1":
        dsp_memories, credits = distributor()
        keep_bidding = True
        while keep_bidding:
            history, credits, dsp_memories = auction(history, credits, dsp_memories)
            print() 
            next_choice = input("Press [1] to run next auction or [Any Key] to stop & extract data: ").strip()
            if next_choice != "1":
                keep_bidding = False
        print("               FINAL SIMULATION METRICS REPORT")
        print("\n [DSP LEDGER & CALIBRATION ANALYSIS]")
        print(f"{'DSP Name':<25} | {'Budget Left':<12} | {'Assigned Niche':<15} | {'Active Weights':<15}")
        for bot, wallet in credits.items():
            niche_target = dsp_memories[bot]["niche"]
            w1 = dsp_memories[bot]["weights"][0]
            w2 = dsp_memories[bot]["weights"][1]
            print(f"{bot:<25} | ${wallet:<11} | {niche_target:<15} | [{w1}, {w2}]")
        print("\n [MARKET WIN QUANTITY DISTRIBUTION]")
        win_counts = {bot: 0 for bot in credits.keys()}
        win_counts["None"] = 0
        for record in history:
            win_counts[record[3]] += 1
        for bot, total_wins in win_counts.items():
            if bot != "None":
                print(f" - {bot:<25} won {total_wins} impressions total.")
        print(f" - System Unsold Placements (No-Bids): {win_counts['None']}")
        print("\n [RAW AUCTION TRANSACTION STREAM]")
        print(f"{'Index':<6} | {'Target Niche':<15} | {'Closing Price':<14} | {'Asset Ceil':<12} | {'Winner Tag':<25}")
        print("-" * 75)
        for idx, record in enumerate(history, 1):
            print(f"{idx:<6} | {record[0]:<15} | ${record[1]:<13} | ${record[2]:<11} | {record[3]:<25}")
            
        print("\n" + "="*70)
        print("                 DATA RETRIEVAL AUDIT COMPLETE")
        print("="*70)
        
    else:
        print("\nExecution terminated. Simulation environment spun down.")
