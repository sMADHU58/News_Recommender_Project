from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

app = Flask(__name__)
# Enable CORS so our frontend index.html can communicate with this API
CORS(app)

# 1. Mock Clickstream Data (Web Usage Mining context)
# Each list represents a single user's session and the categories of articles they clicked.
dataset = [
    ['Tech Industry News', 'Stock Market Updates', 'Global Economics'],
    ['Local Politics', 'Opinion Editorials'],
    ['Sports Highlights', 'Health & Fitness Tips'],
    ['Global Economics', 'Tech Industry News', 'Opinion Editorials'],
    ['Movie Reviews', 'Celebrity Interviews', 'Pop Culture'],
    ['Tech Industry News', 'Stock Market Updates'],
    ['Local Politics', 'Opinion Editorials', 'Daily Weather'],
    ['Sports Highlights', 'Health & Fitness Tips', 'Dietary Science'],
    ['Tech Industry News', 'Stock Market Updates', 'Gadget Reviews'],
    ['Movie Reviews', 'Celebrity Interviews']
]

@app.route('/api/rules', methods=['GET'])
def generate_rules():
    # 2. Data Preprocessing
    # Convert the transaction lists into a boolean array format required by mlxtend
    te = TransactionEncoder()
    te_ary = te.fit(dataset).transform(dataset)
    df = pd.DataFrame(te_ary, columns=te.columns_)

    # 3. Apply the Apriori Algorithm
    # Find frequent itemsets with a minimum support of 20% (appears in 2+ out of 10 sessions)
    frequent_itemsets = apriori(df, min_support=0.2, use_colnames=True)

    # 4. Generate Association Rules
    # Generate rules with a minimum confidence of 60%
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.6)

    # 5. Format the Output for the Frontend
    formatted_rules = []
    for index, row in rules.iterrows():
        # Convert frozensets to lists and grab the primary items
        antecedent = list(row['antecedents'])[0]
        consequent = list(row['consequents'])[0]
        
        # Format the metrics
        confidence = f"{row['confidence'] * 100:.0f}%"
        lift = f"{row['lift']:.2f}"
        
        formatted_rules.append({
            "antecedent": antecedent,
            "consequent": consequent,
            "confidence": confidence,
            "lift": lift
        })

    # Sort rules by highest lift (strongest correlation) and return the top 5
    formatted_rules = sorted(formatted_rules, key=lambda x: float(x['lift']), reverse=True)
    
    return jsonify(formatted_rules[:5])
@app.route('/api/recommend', methods=['GET'])
def get_recommendation():
    # 1. Get the article the user just clicked from the URL
    current_article = request.args.get('article')
    
    if not current_article:
        return jsonify({"error": "No article provided"}), 400

    # 2. Re-run the rules (in a real app, you'd save these to a database so you don't calculate them every time)
    te = TransactionEncoder()
    te_ary = te.fit(dataset).transform(dataset)
    df = pd.DataFrame(te_ary, columns=te.columns_)
    frequent_itemsets = apriori(df, min_support=0.2, use_colnames=True)
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.6)

    # 3. Find a matching recommendation
    recommendations = []
    for index, row in rules.iterrows():
        antecedents = list(row['antecedents'])
        consequents = list(row['consequents'])
        
        # If the user's current article is in the "If" part of the rule...
        if current_article in antecedents:
            recommendations.append({
                "recommended": consequents[0],
                "confidence": f"{row['confidence'] * 100:.0f}%"
            })

    # 4. Return the recommendation with the highest confidence
    if recommendations:
        # Sort by highest confidence
        recommendations = sorted(recommendations, key=lambda x: float(x['confidence'].strip('%')), reverse=True)
        return jsonify(recommendations[0])
    else:
        # Fallback if no rule matches
        return jsonify({"recommended": "General Top News", "confidence": "N/A"})

if __name__ == '__main__':
    # Run the Flask server on port 5000
    app.run(debug=True, port=5000)