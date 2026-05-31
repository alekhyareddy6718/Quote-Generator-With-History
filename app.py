import csv
import random
from io import StringIO
import requests
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, make_response

import database

app = Flask(__name__)
app.secret_key = "quote_generator_super_secret_key"  # Required for Flash notifications

# Pre-seeded high-quality quotes for database offline fallbacks and error handling
FALLBACK_QUOTES = [
    {"content": "The only limit to our realization of tomorrow is our doubts of today.", "author": "Franklin D. Roosevelt"},
    {"content": "The purpose of our lives is to be happy.", "author": "Dalai Lama"},
    {"content": "Life is what happens when you're busy making other plans.", "author": "John Lennon"},
    {"content": "Get busy living or get busy dying.", "author": "Stephen King"},
    {"content": "You only live once, but if you do it right, once is enough.", "author": "Mae West"},
    {"content": "Many of life's failures are people who did not realize how close they were to success when they gave up.", "author": "Thomas A. Edison"},
    {"content": "If you want to live a happy life, tie it to a goal, not to people or things.", "author": "Albert Einstein"},
    {"content": "Never let the fear of striking out keep you from playing the game.", "author": "Babe Ruth"},
    {"content": "Money and success don't change people; they merely amplify what is already there.", "author": "Will Smith"},
    {"content": "Your time is limited, so don't waste it living someone else's life.", "author": "Steve Jobs"},
    {"content": "Not how long, but how well you have lived is the main thing.", "author": "Seneca"},
    {"content": "In order to write about life first you must live it.", "author": "Ernest Hemingway"},
    {"content": "The big lesson in life, baby, is never be scared of anyone or anything.", "author": "Frank Sinatra"},
    {"content": "The secret of getting ahead is getting started.", "author": "Mark Twain"},
    {"content": "Curiosity about life in all of its aspects, I think, is still the secret of great creative people.", "author": "Leo Burnett"}
]

@app.before_request
def initialize_app():
    """
    Initializes the database schema before serving the first incoming request.
    """
    database.init_db()

@app.route('/')
def index():
    """
    Home page route. Renders the interactive quote generator.
    """
    return render_template('index.html')

@app.route('/api/quote')
def api_quote():
    """
    API endpoint to fetch a random quote from the external Quotable API.
    Saves the fetched quote directly into the SQLite database.
    If the external API fails (rate limits, network issues, timeout), 
    gracefully falls back to a curated local database of popular quotes,
    sets a metadata flag, saves to the DB, and returns the record.
    """
    url = "https://api.quotable.io/random"
    quote_text = ""
    author_text = ""
    served_from_fallback = False

    try:
        # Fetch with a strict timeout of 4 seconds to guarantee speed
        response = requests.get(url, timeout=4)
        if response.status_code == 200:
            data = response.json()
            quote_text = data.get("content", "").strip()
            author_text = data.get("author", "Unknown").strip()
        else:
            # Non-200 HTTP response, fall back
            served_from_fallback = True
    except Exception as e:
        # Network errors, DNS resolution failure, or timeout
        print(f"External API exception: {e}. Triggering local fallback.")
        served_from_fallback = True

    if served_from_fallback or not quote_text or not author_text:
        fallback = random.choice(FALLBACK_QUOTES)
        quote_text = fallback["content"]
        author_text = fallback["author"]
        served_from_fallback = True

    try:
        # Save Quote into Database
        saved_quote = database.insert_quote(quote_text, author_text)
        if saved_quote:
            # Include source status in the JSON response
            saved_quote["fallback"] = served_from_fallback
            return jsonify({
                "success": True,
                "data": saved_quote
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to save the quote in the database."
            }), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Database interaction failed: {str(e)}"
        }), 500

@app.route('/api/stats')
def api_stats():
    """
    API endpoint returning database statistics for real-time widgets.
    """
    try:
        statistics = database.get_statistics()
        return jsonify({
            "success": True,
            "data": statistics
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/history')
def history():
    """
    Displays the paginated quote history page.
    Default items per page is 10.
    """
    try:
        page = max(1, int(request.args.get('page', 1)))
    except ValueError:
        page = 1
        
    per_page = 10
    total_items = database.get_total_count()
    quotes = database.get_history(page=page, per_page=per_page)
    
    total_pages = max(1, (total_items + per_page - 1) // per_page)
    
    return render_template(
        'history.html', 
        quotes=quotes, 
        page=page, 
        total_pages=total_pages, 
        total_items=total_items,
        search_query="",
        search_by="all"
    )

@app.route('/search')
def search():
    """
    Handles quote searches by query matching author, content, or both.
    Supports full pagination parameters.
    """
    search_query = request.args.get('q', '').strip()
    search_by = request.args.get('by', 'all').strip()
    
    try:
        page = max(1, int(request.args.get('page', 1)))
    except ValueError:
        page = 1
        
    per_page = 10
    
    if not search_query:
        # If search query is empty, redirect to standard history page
        return redirect(url_for('history'))
        
    total_items = database.get_total_count(search_query=search_query, search_by=search_by)
    quotes = database.get_history(page=page, per_page=per_page, search_query=search_query, search_by=search_by)
    
    total_pages = max(1, (total_items + per_page - 1) // per_page)
    
    return render_template(
        'history.html', 
        quotes=quotes, 
        page=page, 
        total_pages=total_pages, 
        total_items=total_items,
        search_query=search_query,
        search_by=search_by
    )

@app.route('/stats')
def stats():
    """
    Renders the statistics dashboard.
    Fetches calculations from the database layer.
    """
    statistics = database.get_statistics()
    # Fetch 5 latest generated quotes for quick history insights
    recent_quotes = database.get_history(page=1, per_page=5)
    return render_template('stats.html', stats=statistics, recent_quotes=recent_quotes)

@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete(id):
    """
    Deletes a specific quote from the database history.
    """
    success = database.delete_quote(id)
    if success:
        flash("Quote successfully deleted.", "success")
    else:
        flash("Failed to delete the requested quote.", "danger")
        
    # Redirect back to where the request came from or history
    referrer = request.referrer
    if referrer and ('/history' in referrer or '/search' in referrer or '/stats' in referrer):
        return redirect(referrer)
    return redirect(url_for('history'))

@app.route('/delete_all', methods=['GET', 'POST'])
def delete_all():
    """
    Flushes all records from the database table.
    """
    success = database.delete_all_quotes()
    if success:
        flash("All quote history has been successfully cleared.", "success")
    else:
        flash("Failed to clear quote history.", "danger")
        
    return redirect(url_for('history'))

@app.route('/export')
def export():
    """
    Exports the entire quote database entries to a CSV file.
    Streams or returns it as a download response with matching HTTP headers.
    """
    quotes = database.get_all_quotes()
    
    # Create an in-memory string buffer to compile CSV
    si = StringIO()
    cw = csv.writer(si)
    
    # Write header columns
    cw.writerow(['ID', 'Quote Text', 'Author', 'Created At (UTC)'])
    
    # Write row records
    for quote in quotes:
        cw.writerow([
            quote['id'],
            quote['quote'],
            quote['author'],
            quote['created_at']
        ])
        
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=quote_history.csv"
    output.headers["Content-type"] = "text/csv"
    return output

if __name__ == '__main__':
    # Initialize the database explicitly before running the app server
    database.init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
