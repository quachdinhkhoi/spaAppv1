from eapp import app
from flask import render_template
@app.route('/')
def index():
    return render_template('index.html')
@app.route('/overview')
def overview():
    return render_template('overview.html')


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)