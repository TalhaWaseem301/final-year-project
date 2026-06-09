import numpy as np
import psutil
from flask import Flask, jsonify, render_template, request
import pandas as pd
import pickle
import os

app = Flask(__name__)

@app.route('/')
def index():
    # Load data from the Pickle file
    with open('model.pkl', 'rb') as f:
        saved_data = pickle.load(f)
        
    # Load dataset
    df = pd.read_csv('test_data.csv')


    # Extract unique attack types from the dataset
    attack_types = df['Attack'].unique().tolist()

    df_filtered = df[df['Attack'] != 'Benign']
    attack_counts = df_filtered['Attack'].value_counts()

    df_counts = pd.DataFrame({'Attack': attack_counts.index, 'Count': attack_counts.values})
    html_table_data = df_counts.to_dict(orient='records')

    return render_template('index.html', html_table_data=html_table_data, attack_types=attack_types)


@app.route('/get_attack_data', methods=['POST'])
def get_attack_data():
    selected_attack_type = request.json.get('attack_type')
    print(selected_attack_type)
    attack_data = pd.read_csv("test_data.csv")

    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)

    filtered_data = attack_data.loc[attack_data['Attack'] == selected_attack_type]

    if filtered_data.empty:
        return jsonify({'error': 'No data found for the selected attack type.'})

    rest_of_column_data = filtered_data.drop(columns=['Attack'])
    random_row = rest_of_column_data.sample(n=1)
    random_row_processed = random_row.copy()
    prediction = model.predict(random_row_processed)
    random_row_json = random_row.to_json(orient='records')
    
     # Append the random_row to the CSV file
    if os.path.isfile('blocked_user.csv'):
        existing_data = pd.read_csv('blocked_user.csv')
        updated_data = pd.concat([existing_data, random_row], ignore_index=True)
    else:
        updated_data = random_row

     # Append the random_row to the CSV file
    if os.path.isfile('blocked_user.csv'):
        existing_data = pd.read_csv('blocked_user.csv')
        updated_data = pd.concat([existing_data, random_row], ignore_index=True)
    else:
        updated_data = random_row

    updated_data.to_csv('blocked_user.csv', index=False)

    # Assuming the IP address is a column in the random_row DataFrame
    ip_address = random_row['IPV4_SRC_ADDR']
    print(ip_address)
    ip_address = ip_address.to_json(orient="records")
    
    

    return jsonify({
        'selected_attack_type': random_row_json[:-10],  # Adjusting the string slicing
        'prediction': prediction[0],  # Assuming the prediction is a single value
        'ip_address': ip_address
    })
    
@app.route('/network_data')
def network_data_route():
    # Get network I/O counters per interface
    net_io = psutil.net_io_counters(pernic=True)

    network_data = [
        {
            'interface': interface,
            'bytes_sent': stats.bytes_sent,
            'bytes_received': stats.bytes_recv,
        }
        for interface, stats in net_io.items()
    ]

    return jsonify(network_data)

if __name__ == '__main__':
    app.run(debug=True)
