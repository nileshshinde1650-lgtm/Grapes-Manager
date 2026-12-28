from flask import Flask, request
import numpy as np
from PIL import Image
import tensorflow as tf
preprocess_input = lambda x: x/127.5-1.0
app = Flask("app")
quality_model = tf.keras.models.load_model("grape_quality_model.keras", custom_objects={"preprocess_input": preprocess_input})
leaf_model = tf.keras.models.load_model("grape_leaf_model.keras", custom_objects={"preprocess_input": preprocess_input})
quality_classes = ['Formalin-mixed', 'Fresh', 'Rotten']
leaf_classes = ['Black Rot', 'Esca (Black Measles)', 'Leaf Blight', 'Healthy']
farmers = []
try:
    with open("farmers.txt") as f:
        farmers = [line.strip() for line in f if line.strip()]
except:
    pass
def predict(model, classes, file):
    img = Image.open(file).convert("RGB").resize((224, 224))
    arr = np.expand_dims(np.array(img), axis=0)
    pred = model.predict(arr)[0]
    i = int(np.argmax(pred))
    return classes[i], round(float(pred[i]) * 100, 2)
@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    if request.method == "POST":
        if request.files.get("quality_image"):
            name, conf = predict(quality_model, quality_classes, request.files["quality_image"])
            grade = "A" if name == "Fresh" and conf >= 90 else "B" if name == "Fresh" and conf >= 75 else "C" if name == "Fresh" else "Reject"
            result = f"Grape Quality: {name} ({conf}%)|Grade:{grade}|Score:{conf}/100"
        elif request.files.get("leaf_image"):
            name, conf = predict(leaf_model, leaf_classes, request.files["leaf_image"])
            result = f"Leaf Disease: {name} ({conf}%)"
        elif request.form.get("pay_name"):
            for i, f in enumerate(farmers):
                if request.form["pay_name"].lower() in f.lower():
                    old = int(f.split("Udhari:")[1])
                    new = old - int(request.form["pay_amount"])
                    farmers[i] = f.split("Udhari:")[0] + "Udhari: " + str(new)
            open("farmers.txt", "w").write("\n".join(farmers) + "\n")
            result = "Payment Jama Jhala"
        elif request.form.get("farmer"):
            result = f"Farmer Saved: {request.form['farmer']} | Village: {request.form['village']} | Mobile: {request.form['mobile']} | Acres: {request.form['acres']}|Udhari:{request.form['udhari']}"
            farmers.append(result)
            open("farmers.txt", "a").write(result + "\n")
    total_udhari = sum(int(f.split("Udhari:")[1]) for f in farmers if "Udhari:" in f)
    search = request.args.get("search", "").lower()
    filtered = [f for f in farmers if search in f.lower()]
    farmer_list="<br>".join(filtered)
    return f"""
    <style>
body{{font-family:Arial;background:#e8f5e9;text-align:center;}}
input{{padding:10px;width:250px;}}
button{{padding:10px 20px;background:green;color:white;}}
</style><h1>Smart Grape AI</h1>
    <h2>{result}</h2>
    <h3>Farmer Management</h3>
<form method="post">
<input name="farmer" placeholder="Farmer Name"><br><br>
<input name="village" placeholder="Village"><br><br>
<input name="mobile" placeholder="Mobile Number"><br><br>
<input name="acres" placeholder="Farm Acres"><br><br>
<input name="udhari" placeholder="Udhari Amount">
<button>Save Farmer</button>
</form>
<form method="get"><input name="search" placeholder="Search Farmer"><button>Search</button></form>
<a href="/">Show All</a>
<form method="post">
<h3>Payment Jama</h3>
<input name="pay_name" placeholder="Farmer Name"><br><br>
<input name="pay_amount" placeholder="Payment Amount"><br><br>
<button>Payment Jama</button>
</form>
<h3>Farmers List</h3>
<h3>Total Udhari: Rs. {total_udhari}</h3>
<h3>Total Farmers: {len(farmers)}</h3>
<p>{farmer_list}</p>
    <h3>Grape Quality Check</h3>
    <form method="post" enctype="multipart/form-data">
      <input type="file" name="quality_image" accept="image/_" required>
      <button>Check Quality</button>
    </form>
    <h3>Leaf Disease Check</h3>
    <form method="post" enctype="multipart/form-data">
      <input type="file" name="leaf_image" accept="image/*" required>
      <button>Check Disease</button>
    </form>
"""""    
import webbrowser
webbrowser.open("http://127.0.0.1:5000")
app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)