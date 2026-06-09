import numpy as np
import pandas as pd
import pickle

# Load dataset
df = pd.read_csv('NF-UQ-NIDS.csv')

# Extract features and labels
states = df[['PROTOCOL', 'TCP_FLAGS']].values
actions = df['Label'].values
attack_labels = df['Attack'].values

# Unique states, actions, and attacks
unique_states = np.unique(states, axis=0)
unique_actions = np.unique(actions)
unique_attacks = np.unique(attack_labels)

# Initialize Q-table
q_table = np.zeros((len(unique_states), len(unique_actions), len(unique_attacks)))

# Q-learning parameters
learning_rate = 0.1
discount_factor = 0.7
exploration_prob = 0.2
num_episodes = 10000

# Training loop
for episode in range(num_episodes):
    state_index = np.random.randint(0, len(unique_states))

    while True:
        # Choose action and attack index
        if np.random.rand() < exploration_prob:
            action_index = np.random.randint(0, len(unique_actions))
            attack_index = np.random.randint(0, len(unique_attacks))
        else:
            action_index, attack_index = np.unravel_index(np.argmax(q_table[state_index]), q_table[state_index].shape)

        # Simulate transition
        next_state_index = np.random.randint(0, len(unique_states))

        # Determine reward
        reward = 1 if attack_labels[next_state_index] != "Benign" else 0

        # Q-learning update
        q_table[state_index, action_index, attack_index] += learning_rate * (
            reward + discount_factor * np.max(q_table[next_state_index]) - q_table[state_index, action_index, attack_index]
        )

        state_index = next_state_index

        # Termination condition
        if np.random.rand() < 0.1:
            break

# Save the Q-table, states, and labels as a Pickle file
data_to_save = {
    "q_table": q_table,
    "unique_states": unique_states,
    "unique_actions": unique_actions,
    "unique_attacks": unique_attacks,
    "attack_labels": list(attack_labels)  # Convert to list for consistent storage
}

with open('q_table.pkl', 'wb') as f:
    pickle.dump(data_to_save, f)
