### cnn_bilstm

| Layer | Type | Output shape | Activation | Parameters |
|---|---|---|---|---|
| embedding | Embedding | (128, 32) | - | 4096 |
| conv1 | Conv1D | (128, 64) | relu | 10304 |
| pool1 | MaxPooling1D | (64, 64) | - | 0 |
| bilstm | Bidirectional | (128,) | - | 66048 |
| dense1 | Dense | (64,) | relu | 8256 |
| dropout | Dropout | (64,) | - | 0 |
| output | Dense | (1,) | sigmoid | 65 |
| **Total** | | | | **88769** |

### cnn_cnn

| Layer | Type | Output shape | Activation | Parameters |
|---|---|---|---|---|
| embedding | Embedding | (128, 32) | - | 4096 |
| conv1 | Conv1D | (128, 64) | relu | 10304 |
| pool1 | MaxPooling1D | (64, 64) | - | 0 |
| conv2 | Conv1D | (64, 64) | relu | 20544 |
| gmp | GlobalMaxPooling1D | (64,) | - | 0 |
| dense1 | Dense | (64,) | relu | 4160 |
| dropout | Dropout | (64,) | - | 0 |
| output | Dense | (1,) | sigmoid | 65 |
| **Total** | | | | **39169** |

### cnn_lstm

| Layer | Type | Output shape | Activation | Parameters |
|---|---|---|---|---|
| embedding | Embedding | (128, 32) | - | 4096 |
| conv1 | Conv1D | (128, 64) | relu | 10304 |
| pool1 | MaxPooling1D | (64, 64) | - | 0 |
| lstm | LSTM | (64,) | tanh | 33024 |
| dense1 | Dense | (64,) | relu | 4160 |
| dropout | Dropout | (64,) | - | 0 |
| output | Dense | (1,) | sigmoid | 65 |
| **Total** | | | | **51649** |

### bilstm_only

| Layer | Type | Output shape | Activation | Parameters |
|---|---|---|---|---|
| embedding | Embedding | (128, 32) | - | 4096 |
| bilstm | Bidirectional | (128,) | - | 49664 |
| dense1 | Dense | (64,) | relu | 8256 |
| dropout | Dropout | (64,) | - | 0 |
| output | Dense | (1,) | sigmoid | 65 |
| **Total** | | | | **62081** |
