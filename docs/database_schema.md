
# Fitness AI Coach Database Schema

## 1. Purpose（設計目的）

使用 SQLite 永久保存使用者的訓練紀錄，讓使用者可以新增、查詢、修改及刪除紀錄，並比較不同日期的訓練量。

- 每一筆訓練紀錄代表一組訓練，可以保存每組不同的重量及次數。
- 使用主鍵與外鍵管理使用者和訓練紀錄之間的關聯。
- 不另外儲存總組數，而是透過 SQL 查詢計算。

## 2. Users Table（使用者資料表）

資料表名稱：`users`

| 欄位名稱 | SQLite 型別 | 約束條件 | 用途 |
|---|---|---|---|
| user_id | INTEGER | PRIMARY KEY | 唯一識別使用者 |
| name | TEXT | NOT NULL | 使用者名稱，允許同名 |

在一般 SQLite 資料表中，`INTEGER PRIMARY KEY` 可以在新增紀錄時自動分配整數 ID。

## 3. Workouts Table（訓練紀錄資料表）

資料表名稱：`workouts`

| 欄位名稱 | SQLite 型別 | 約束條件 | 用途 |
|---|---|---|---|
| workout_id | INTEGER | PRIMARY KEY | 唯一識別一組訓練紀錄 |
| user_id | INTEGER | NOT NULL、FOREIGN KEY | 紀錄所屬的使用者 |
| exercise | TEXT | NOT NULL | 訓練動作名稱 |
| set_number | INTEGER | NOT NULL、CHECK | 組別順序，從 1 開始 |
| weight_kg | REAL | NOT NULL、CHECK | 重量大於 0 且不超過 250 kg |
| reps | INTEGER | NOT NULL、CHECK | 1～99 的整數 |
| training_date | TEXT | NOT NULL | 實際訓練日期 |
| created_at | TEXT | NOT NULL | 紀錄建立時間 |

### 範例資料

| workout_id | user_id | exercise | set_number | weight_kg | reps | training_date | created_at |
|---|---|---|---|---|---|---|---|
| 101 | 1 | bench_press | 1 | 90 | 8 | 2026-11-17 | 2026-11-17T18:00:00 |
| 102 | 1 | bench_press | 2 | 90 | 8 | 2026-11-17 | 2026-11-17T18:05:00 |
| 103 | 1 | bench_press | 3 | 85 | 10 | 2026-11-17 | 2026-11-17T18:10:00 |

`training_date` 與 `created_at` 必須分開儲存，避免使用者事後補登紀錄時，將建立日期誤認為訓練日期。

## 4. Relationships（資料表關聯）

`users` 與 `workouts` 為一對多（One-to-Many）關係。

- 一位使用者可以擁有多筆訓練紀錄。
- 每筆訓練紀錄必須屬於一位使用者。
- `workouts.user_id` 透過外鍵參照 `users.user_id`。

外鍵欄位定義：

```sql
user_id INTEGER NOT NULL
    REFERENCES users(user_id) ON DELETE CASCADE
```

`ON DELETE CASCADE` 表示刪除父資料表 `users` 中的一筆使用者紀錄時，會連帶刪除子資料表 `workouts` 中屬於該使用者的訓練紀錄，但不影響其他使用者。

SQLite 必須在每個資料庫連線建立後、開始交易前啟用外鍵檢查：

```sql
PRAGMA foreign_keys = ON;
```

## 5. Constraints（資料庫約束條件）

### 5.1 PRIMARY KEY（主鍵）

`users.user_id` 與 `workouts.workout_id` 分別作為各自資料表的主鍵，用來唯一識別每筆紀錄。

### 5.2 NOT NULL（非空值）

必要欄位不可為 `NULL`，避免訓練紀錄缺少使用者、動作、重量、次數或日期等必要資訊。

### 5.3 CHECK（檢查約束）

組別編號必須從 1 開始：

```sql
CHECK(set_number >= 1)
```

訓練重量必須大於 0 且不超過 250 公斤：

```sql
CHECK(weight_kg > 0 AND weight_kg <= 250)
```

訓練次數必須介於 1 至 99：

```sql
CHECK(reps >= 1 AND reps <= 99)
```

以上為範圍約束。SQLite 一般資料表的 INTEGER 型別宣告不一定會拒絕小數，因此 `set_number` 與 `reps` 的嚴格整數檢查須在 Day 9 實作並驗證。

日期格式也需由應用程式驗證。

### 5.4 UNIQUE（唯一性約束）

同一位使用者、同一天、同一個動作，不允許重複的組別編號。

```sql
UNIQUE(user_id, training_date, exercise, set_number)
```

這是複合唯一性約束（Composite Unique Constraint）。

個別欄位可以重複，但四個欄位的組合不能完全相同。

### 5.5 雙層資料驗證

- Python：透過驗證函式提前拒絕不合法的輸入，並提供清楚的錯誤訊息。
- SQLite：透過資料庫約束，防止違反約束的資料被寫入，即使其他程式沒有呼叫 Python 驗證函式。
- Python 的業務驗證規則應與資料庫的約束條件一致。

## 6. Query Design（查詢設計）

### 6.1 查詢指定訓練紀錄（SELECT）

查詢使用者 1 在 2026-11-17 的槓鈴臥推紀錄，取得每組的重量、次數及組別編號，並按照組別由小到大排列。

```sql
SELECT weight_kg, reps, set_number
FROM workouts
WHERE user_id = 1
    AND exercise = 'bench_press'
    AND training_date = '2026-11-17'
ORDER BY set_number ASC;
```

### 6.2 計算總組數（COUNT）

計算使用者 1 在 2026-11-17 完成的槓鈴臥推總組數。

每列代表一組，因此不需要另外儲存總組數欄位。

```sql
SELECT COUNT(*) AS total_sets
FROM workouts
WHERE user_id = 1
    AND exercise = 'bench_press'
    AND training_date = '2026-11-17';
```

### 6.3 計算總訓練量（SUM）

計算使用者 1 在 2026-11-17 的槓鈴臥推總訓練量。

總訓練量為所有組別的重量乘以次數後加總。

```sql
SELECT SUM(weight_kg * reps) AS total_volume
FROM workouts
WHERE user_id = 1
    AND exercise = 'bench_press'
    AND training_date = '2026-11-17';
```

### 6.4 比較不同日期的訓練量（GROUP BY）

查詢使用者 1 在不同日期的槓鈴臥推總訓練量，依日期分組並由早到晚排序。

```sql
SELECT training_date, SUM(weight_kg * reps) AS total_volume
FROM workouts
WHERE user_id = 1
    AND exercise = 'bench_press'
GROUP BY training_date
ORDER BY training_date ASC;
```

### 6.5 更新指定訓練紀錄（UPDATE）

將屬於使用者 1 的 workout_id = 102 修改為 92.5 公斤、7 次，其他紀錄保持不變。

```sql
UPDATE workouts
SET weight_kg = 92.5,
    reps = 7
WHERE workout_id = 102
    AND user_id = 1;
```

### 6.6 刪除指定訓練紀錄（DELETE）

刪除屬於使用者 1 的 workout_id = 103，避免操作其他使用者的紀錄。

```sql
DELETE FROM workouts
WHERE workout_id = 103
    AND user_id = 1;
```

### 6.7 查詢及安全注意事項

- 查無符合條件的紀錄時，`COUNT(*)` 回傳 0，`SUM()` 回傳 NULL。
- Python 的 `sqlite3` 會將 SQL 的 NULL 轉換成 None。
- 缺少訓練紀錄不等於訓練量為 0。
- 查詢、更新及刪除個人紀錄時，必須限制操作的 user_id。
- 未來加入登入系統後，應從已驗證的身分取得使用者 ID，而非信任任意輸入。
- 上述固定值為教學範例，實際 Python 程式應使用參數化查詢，避免直接拼接使用者輸入。
- SQL 負責資料儲存、查詢與統計。
- Python 負責業務邏輯及錯誤處理。
- LLM 根據受控工具取得的資料生成回答，不自行編造訓練數據。
