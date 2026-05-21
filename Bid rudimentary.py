#Bidding basic
import random

history = []
memory = {"A1":[0.6, 0.65], "A2": [0.6, 0.65]}
credits = {"Manual":0, "A1":0, "A2":0}

def quality_score(top_bidders, history):
    score = {}
    for name in top_bidders:
        score[name] = 0
        for bids in history:
            if bids[0] == name:
                score[name]+=1
    return score

def billing(name, bid, credits):
    credits[name] -= bid

def auction(history, credits, memory):
    ceil = random.randint(10,100)
    floor = int(ceil * random.uniform(0.20, 0.60))
    print(f"We found a bid worth {ceil}!")
    while True:
        try:
            manual = float(input("How much do you bid? "))
            if manual > credits["Manual"]:
                manual = 0
                print("Bid failed credit too low!")
                break
            break
        except:
            print("Please enter a valid bid!")
    algo_1_bid, memory = algorithm("A1", ceil, history, memory, credits)
    algo_2_bid, memory = algorithm("A2", ceil, history, memory, credits)
    group = {"Manual": manual, "A1": algo_1_bid, "A2": algo_2_bid}
    max_bid = max(group.values())
    if max_bid > floor:
        top_bidders = [name for name, bid in group.items() if bid == max_bid]
        if len(top_bidders) >1:
            score = quality_score(top_bidders, history)
            final_score = {}
            for name in top_bidders:
                if score[name] != 0:
                    final_score[name] = group[name] * score[name]
                else:
                    final_score[name] = group[name]
            winning_score = max(final_score.values())
            contestors = [name for name, score in final_score.items() if score == winning_score]
            if len(contestors) >1:
                winner = random.choice(contestors)
                bid = group[winner]
                billing(winner, bid, credits)
                print(f"{winner} won!")
                add = [winner, bid]
                history.append(add)
            else:
                winner = contestors[0]
                bid = group[winner]
                billing(winner, bid, credits)
                print(f"{winner} won!")
                add = [winner, bid]
                history.append(add)
        else:
            winner = top_bidders[0]
            bid = group[winner]
            billing(winner, bid, credits)
            print(f"{winner} won!")
            add = [winner, bid]
            history.append(add)
    else:
        print("Bid cancelled price too low")
        add = ["None", 0]
        history.append(add)
    return history, memory

def algorithm(name, ceil, history, memory, credits):
    rev_history = history[::-1]
    streak = 0
    for i in range(min(3, len(rev_history))):
        bids = rev_history[i]
        if bids[0] == name:
            streak += 1       
    calibration = memory[name]
    if streak == 0 and len(rev_history) >= 1:
        calibration[0] = calibration[1]
        calibration[1] = min(1.0, round(calibration[1] + random.uniform(0.01, 0.10), 2))
    elif streak == 3:
        calibration[1] = calibration[0]
        calibration[0] = max(0.40, round(calibration[0] - random.uniform(0.01, 0.10), 2)) 
    memory[name] = calibration
    bid_percentage = random.uniform(calibration[0], calibration[1])
    bid = round(ceil * bid_percentage, 2)
    budget = credits[name]
    if bid > budget:
        bid = 0   
    return bid, memory

if __name__ == "__main__":
    print("Welcome to ViBid where you can simulate bidding for advertisement like!")
    print("Select 1 to start")
    print("Select any key to exit")

    ch1 = input("What do you choose? ")

    if ch1 == '1':
        print("Select credits for each bidder!")
        while True:
            try:
                manual = int(input("How much credits will you like to have? "))
                if manual >= 0:
                    credits["Manual"] = manual
                    break
                else:
                    print("Please select a positive value!")
            except:
                print("Please select a valid number!")
                    
        while True:
            try:
                a1 = int(input("How much credits will you like to let the algorithm 1 have? "))
                if a1 >= 0:
                    credits["A1"] = a1
                    break
                else:
                    print("Please select a positive number!")
            except:
                print("Please select a valid number!")

        while True:
            try:
                a2 = int(input("How much credits will you like to let the algorithm 2 have? "))
                if a2 >= 0:
                    credits["A2"] = a2
                    break
                else:
                    print("Please select a positive number!")
            except:
                print("Please select a valid number!")

        print("Let's start bidding then!")
        print()

        while True:
            print("Select 1 to bid")
            print("Select 2 to exit")
            print()

            ch2 = input("What do you choose? ")

            if ch2 == "1":
                history, memory = auction(history, credits, memory)
                print()
            elif ch2 == "2":
                print()
                print("Final report")
                print(history)
                print(credits)
                print(memory)
                break
            else:
                print("Please select a valid choice!")
            
    


        
        
        
    
    
                
        
                
    
    
