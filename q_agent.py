import random


class QLearningAgent:
    """
    وكيل التعلم المعزز باستخدام خوارزمية Q-Learning
    يعمل ببايثون الصافي بدون الحاجة لأي مكتبات خارجية.
    """

    def __init__(self, n_actions, alpha=0.15, gamma=0.95, epsilon=1.0, epsilon_decay=0.992, epsilon_min=0.02):
        self.n_actions = n_actions
        self.alpha = alpha                  # معدل التعلم (Learning Rate)
        self.gamma = gamma                  # عامل الخصم (Discount Factor)
        self.epsilon = epsilon              # معدل الاستكشاف (Exploration Rate)
        self.epsilon_decay = epsilon_decay  # تناقص الاستكشاف تدريجياً
        self.epsilon_min = epsilon_min      # الحد الأدنى للاستكشاف
        self.q_table = {}                   # جدول القيم: {state: [q0, q1, ...]}
        self.episodes = 0
        self.reward_history = []

    def get_q_values(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0] * self.n_actions
        return self.q_table[state]

    def choose_action(self, state, training=True):
        # سياسة Epsilon-Greedy: استكشاف عشوائي أو اختيار أفضل فعل متعلَّم
        if training and random.random() < self.epsilon:
            return random.randrange(self.n_actions)
        q_values = self.get_q_values(state)
        max_q = max(q_values)
        best_actions = [i for i, q in enumerate(q_values) if q == max_q]
        return random.choice(best_actions)

    def learn(self, state, action, reward, next_state, done):
        # معادلة بلمان (Bellman Equation) لتحديث قيمة الفعل
        current_q = self.get_q_values(state)[action]
        next_max_q = 0.0 if done else max(self.get_q_values(next_state))
        target_q = reward + self.gamma * next_max_q
        self.q_table[state][action] = current_q + self.alpha * (target_q - current_q)

    def end_episode(self, total_reward):
        self.episodes += 1
        self.reward_history.append(total_reward)
        if len(self.reward_history) > 80:
            self.reward_history.pop(0)
        if self.epsilon > self.epsilon_min:
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def reset(self):
        self.q_table.clear()
        self.epsilon = 1.0
        self.episodes = 0
        self.reward_history.clear()