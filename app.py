from flask import Flask, render_template, request
from tokopaedi import search, SearchFilters
import pandas as pd

app = Flask(__name__)

@app.template_filter('format_rupiah')
def format_rupiah(value):
    try:
        val = float(value)
        return "Rp. {:,.0f}".format(val).replace(",", ".")
    except (ValueError, TypeError):
        return str(value) if value else ""

@app.route('/', methods=['GET', 'POST'])
def index():
    products = []
    error = None
    if request.method == 'POST':
        keyword = request.form['keyword']
        filters_kwargs = {}

        # Integer fields
        int_fields = ['pmin', 'pmax', 'condition', 'shop_tier', 'latest_product']
        for field in int_fields:
            val = request.form.get(field)
            if val:
                filters_kwargs[field] = int(val)

        # Float field
        rt = request.form.get('rt')
        if rt:
            filters_kwargs['rt'] = float(rt)

        # Boolean fields (checkbox, True if checked)
        bool_fields = [
            'bebas_ongkir_extra', 'is_discount'
        ]
        for field in bool_fields:
            filters_kwargs[field] = request.form.get(field) == 'true'

        try:
            filters = SearchFilters(**filters_kwargs)
            results = search(keyword, max_result=10, debug=False, filters=filters)
            results.enrich_details(debug=False)
            results.enrich_reviews(max_result=50, debug=False)
            df = pd.json_normalize(results.json())
            products = df[["product_id", "product_name", "price", "price_original",
                           "discount_percentage","rating","shop.name"]].to_dict(orient="records")
        except Exception as e:
            error = str(e)
    return render_template('index.html', products=products, error=error)