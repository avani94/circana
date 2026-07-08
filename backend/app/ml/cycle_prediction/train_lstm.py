"""Trains a small LSTM to predict next cycle length / energy dips from a
user's historical cycle-length + daily energy time series.

Run: python -m app.ml.cycle_prediction.train_lstm
"""
import numpy as np
import torch
import torch.nn as nn
from app.ml.data.synthetic_data_generator import generate_cycle_history

SEQ_LEN = 6


class CycleLSTM(nn.Module):
    def __init__(self, hidden_size: int = 32):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden_size, batch_first=True)
        self.head = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :])


def make_sequences(lengths: np.ndarray, seq_len: int = SEQ_LEN):
    xs, ys = [], []
    for i in range(len(lengths) - seq_len):
        xs.append(lengths[i : i + seq_len])
        ys.append(lengths[i + seq_len])
    x = torch.tensor(np.array(xs), dtype=torch.float32).unsqueeze(-1)
    y = torch.tensor(np.array(ys), dtype=torch.float32).unsqueeze(-1)
    return x, y


def train(epochs: int = 200, lr: float = 0.01) -> CycleLSTM:
    df = generate_cycle_history()
    lengths = df["cycle_length"].to_numpy(dtype=np.float32)
    x, y = make_sequences(lengths)

    model = CycleLSTM()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()

    for epoch in range(epochs):
        optimizer.zero_grad()
        pred = model(x)
        loss = loss_fn(pred, y)
        loss.backward()
        optimizer.step()
        if epoch % 50 == 0:
            print(f"epoch {epoch}: loss={loss.item():.4f}")

    return model


if __name__ == "__main__":
    trained = train()
    torch.save(trained.state_dict(), "cycle_lstm.pt")
    print("Saved cycle_lstm.pt")
