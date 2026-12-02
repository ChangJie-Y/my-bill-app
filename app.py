from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = "ajax_bill.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            remark TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>丝滑版记账本</title>
        <style>
            body { font-family: sans-serif; background: #e9ecef; padding-top: 50px; }
            .card { background: white; width: 400px; margin: auto; padding: 30px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #333; }
            .input-group { display: flex; gap: 10px; margin-bottom: 20px; }
            input { flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 6px; }
            button { padding: 10px 20px; background: #28a745; color: white; border: none; border-radius: 6px; cursor: pointer; }
            button:hover { background: #218838; }
            ul { list-style: none; padding: 0; }
            li { background: #f8f9fa; margin-bottom: 10px; padding: 12px; border-left: 4px solid #28a745; border-radius: 6px; }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>记账本 (AJAX版)</h1>
            <div class="input-group">
                <input type="text" id="bill_input" placeholder="输入账单明细...">
                <button onclick="addBill()">记一笔</button>
            </div>
            <ul id="bill_list">
                <!-- 账单列表会通过 JS 动态插入到这里 -->
            </ul>
        </div>

        <script>
            // 页面加载完成后，立刻拉取一次历史账单
            window.onload = function() {
                loadBills();
            };

            // 1. 获取并渲染账单列表
            function loadBills() {
                fetch('/api/bills')
                .then(res => res.json())
                .then(data => {
                    const list = document.getElementById("bill_list");
                    list.innerHTML = ""; // 先清空旧列表
                    data.forEach(bill => {
                        const li = document.createElement("li");
                        li.innerText = bill.remark;
                        list.appendChild(li);
                    });
                });
            }

            // 2. 添加账单
            function addBill() {
                const input = document.getElementById("bill_input");
                const text = input.value.trim();
                if (!text) {
                    alert("请输入账单内容！");
                    return;
                }

                // 发送 POST 请求
                fetch('/api/add', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ "remark": text }) // 把数据打包成 JSON
                })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        input.value = ""; // 清空输入框
                        loadBills();      // 重新加载列表
                    }
                });
            }
        </script>
    </body>
    </html>
    """

@app.route("/api/bills")
def get_bills():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT remark FROM bills ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    bill_list = [{"remark": row[0]} for row in rows]
    return jsonify(bill_list)

@app.route("/api/add", methods=["POST"])
def add_bill():
    data = request.get_json()
    remark = data.get("remark")
    
    if remark:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO bills (remark) VALUES (?)", (remark,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success"})
    
    return jsonify({"status": "error", "message": "数据为空"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
