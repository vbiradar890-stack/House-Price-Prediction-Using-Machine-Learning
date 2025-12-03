"""
Final Flask Web App for Bengaluru House Price Prediction
✨ With "Select" + "Other" dropdown options and editable society field
"""

from flask import Flask, request, render_template_string
import joblib, pandas as pd, logging
from config import MODEL_PATH, SCALER_PATH, FLASK_CONFIG, COLUMNS_PATH
from src.data_loader import load_bengaluru_data
from pathlib import Path

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

model, scaler, model_columns = None, None, None

def load_artifacts():
    global model, scaler, model_columns
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    model_columns = joblib.load(COLUMNS_PATH)
    logger.info("✅ Model, Scaler & Columns loaded successfully.")

# ✅ Safe dataset load
try:
    dataset_path = Path(__file__).resolve().parent / "data/raw/Bengaluru_House_Data.csv"
    df_ref = load_bengaluru_data(str(dataset_path))
    area_types = ["select"] + sorted(df_ref['area_type'].dropna().unique().tolist()) + ["other"]
    availabilities = ["select"] + sorted(df_ref['availability'].dropna().unique().tolist()) + ["other"]
    societies = ["select"] + sorted(df_ref['society'].dropna().unique().tolist()) + ["other"]
    locations = ["select"] + sorted(df_ref['location'].dropna().unique().tolist()) + ["other"]
except Exception as e:
    logger.error(f"⚠️ Failed to load dataset categories: {e}")
    area_types, availabilities, societies, locations = ["select","other"], ["select","other"], ["select","other"], ["select","other"]

# --------------------------------------------------------
HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Bengaluru House Price Predictor</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-select@1.14.0-beta3/dist/css/bootstrap-select.min.css">
  <style>
    body { background: linear-gradient(135deg, #00c6ff, #0072ff); font-family: 'Poppins', sans-serif; }
    .card { max-width: 700px; margin: 60px auto; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
    .card-header { background-color: #0072ff; color: white; border-radius: 16px 16px 0 0; }
    .modal-content { border-radius: 16px; }
  </style>
</head>
<body>
  <div class="card p-4">
    <div class="card-header text-center">
      <h3>🏠 Bengaluru House Price Predictor</h3>
    </div>
    <div class="card-body">
      <form id="predictForm">
        <div class="mb-3">
          <label>Total Area (sqft)</label>
          <input name="total_sqft" type="number" class="form-control" required>
        </div>
        <div class="mb-3">
          <label>Bathrooms</label>
          <input name="bath" type="number" class="form-control" required>
        </div>
        <div class="mb-3">
          <label>BHK</label>
          <input name="BHK" type="number" class="form-control" required>
        </div>

        <div class="mb-3">
          <label>Area Type</label>
          <select class="form-select selectpicker" data-live-search="true" name="area_type" required>
            {% for val in area_types %}
              <option value="{{ val }}">{{ val.title() }}</option>
            {% endfor %}
          </select>
        </div>

        <div class="mb-3">
          <label>Availability</label>
          <select class="form-select selectpicker" data-live-search="true" name="availability" required>
            {% for val in availabilities %}
              <option value="{{ val }}">{{ val.title() }}</option>
            {% endfor %}
          </select>
        </div>

        <!-- Society Dropdown + Custom Input -->
        <div class="mb-3">
          <label>Society</label>
          <div class="input-group">
            <select class="form-select selectpicker" data-live-search="true" name="society_dropdown" id="societySelect">
              {% for val in societies %}
                <option value="{{ val }}">{{ val.title() }}</option>
              {% endfor %}
            </select>
            <input type="text" class="form-control" name="society_custom" id="societyCustom" placeholder="Type society name if not listed">
          </div>
        </div>

        <div class="mb-3">
          <label>Location</label>
          <select class="form-select selectpicker" data-live-search="true" name="location" required>
            {% for val in locations %}
              <option value="{{ val }}">{{ val.title() }}</option>
            {% endfor %}
          </select>
        </div>

        <button type="submit" class="btn btn-primary w-100 py-2">Predict Price</button>
      </form>
    </div>
  </div>

  <!-- Modal -->
  <div class="modal fade" id="resultModal" tabindex="-1">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header bg-primary text-white">
          <h5 class="modal-title">🏡 Prediction Summary</h5>
          <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <p><strong>Total Area:</strong> <span id="m_total_sqft"></span> sqft</p>
          <p><strong>Bathrooms:</strong> <span id="m_bath"></span></p>
          <p><strong>BHK:</strong> <span id="m_bhk"></span></p>
          <p><strong>Area Type:</strong> <span id="m_area_type"></span></p>
          <p><strong>Availability:</strong> <span id="m_availability"></span></p>
          <p><strong>Society:</strong> <span id="m_society"></span></p>
          <p><strong>Location:</strong> <span id="m_location"></span></p>
          <hr>
          <h4 class="text-center text-success">💰 Predicted Price: ₹ <span id="m_prediction"></span></h4>
        </div>
      </div>
    </div>
  </div>

  <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/bootstrap-select@1.14.0-beta3/dist/js/bootstrap-select.min.js"></script>
  <script>
    $(document).ready(function(){
      $('.selectpicker').selectpicker();

      // Handle society input logic
      $('#societySelect').on('changed.bs.select', function() {
        if ($(this).val() === 'other') {
          $('#societyCustom').val('').prop('disabled', false).focus();
        } else {
          $('#societyCustom').val($(this).val()).prop('disabled', true);
        }
      });
    });

    $('#predictForm').on('submit', async function(e){
      e.preventDefault();
      const data = Object.fromEntries(new FormData(this).entries());

      // Society logic: prefer custom if entered
      data.society = data.society_custom || data.society_dropdown;
      delete data.society_dropdown;
      delete data.society_custom;

      const response = await fetch('/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
      });
      const result = await response.json();
      if(result.success){
        $('#m_total_sqft').text(data.total_sqft);
        $('#m_bath').text(data.bath);
        $('#m_bhk').text(data.BHK);
        $('#m_area_type').text(data.area_type);
        $('#m_availability').text(data.availability);
        $('#m_society').text(data.society);
        $('#m_location').text(data.location);
        $('#m_prediction').text(Number(result.prediction).toLocaleString());
        new bootstrap.Modal(document.getElementById('resultModal')).show();
      } else {
        alert(result.error || "Error occurred");
      }
    });
  </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML,
        area_types=area_types,
        availabilities=availabilities,
        societies=societies,
        locations=locations
    )

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        df = pd.DataFrame([data])
        df = pd.get_dummies(df, columns=['area_type','availability','society','location'])
        for col in model_columns:
            if col not in df.columns:
                df[col] = 0
        df = df[model_columns]
        df[['total_sqft','bath','BHK']] = scaler.transform(df[['total_sqft','bath','BHK']])
        pred = model.predict(df)[0]
        return {"success": True, "prediction": round(pred, 2)}
    except Exception as e:
        logger.error(e)
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    load_artifacts()
    app.run(debug=FLASK_CONFIG['DEBUG'], host=FLASK_CONFIG['HOST'], port=FLASK_CONFIG['PORT'])
