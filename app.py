from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import json
from datetime import datetime
from utils.screening import screen_resume, extract_text_from_pdf, extract_text_from_docx
from utils.database import (
    init_db, get_db_connection,
    save_job, get_all_jobs, get_job_by_id, delete_job,
    save_candidate, get_candidates_by_job, delete_candidate,
    save_screening_result, get_results_by_job
)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    jobs = get_all_jobs()
    return render_template('index.html', jobs=jobs)


@app.route('/jobs')
def jobs():
    all_jobs = get_all_jobs()
    return render_template('jobs.html', jobs=all_jobs)


@app.route('/job/new', methods=['GET', 'POST'])
def new_job():
    if request.method == 'POST':
        data = request.get_json()
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        requirements = data.get('requirements', '').strip()
        skills = data.get('skills', '').strip()

        if not title or not description:
            return jsonify({'success': False, 'error': 'Title and description are required'}), 400

        job_id = save_job(title, description, requirements, skills)
        return jsonify({'success': True, 'job_id': job_id})

    return render_template('new_job.html')


@app.route('/job/<int:job_id>')
def job_detail(job_id):
    job = get_job_by_id(job_id)
    if not job:
        return redirect(url_for('jobs'))
    results = get_results_by_job(job_id)
    return render_template('job_detail.html', job=job, results=results)


@app.route('/job/<int:job_id>/delete', methods=['POST'])
def remove_job(job_id):
    delete_job(job_id)
    return jsonify({'success': True})


@app.route('/job/<int:job_id>/screen', methods=['POST'])
def screen_candidates(job_id):
    job = get_job_by_id(job_id)
    if not job:
        return jsonify({'success': False, 'error': 'Job not found'}), 404

    if 'resumes' not in request.files:
        return jsonify({'success': False, 'error': 'No files uploaded'}), 400

    files = request.files.getlist('resumes')
    results = []

    job_text = f"{job['title']} {job['description']} {job['requirements']} {job['skills']}"

    for file in files:
        if file and allowed_file(file.filename):
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            ext = filename.rsplit('.', 1)[1].lower()
            if ext == 'pdf':
                resume_text = extract_text_from_pdf(filepath)
            elif ext == 'docx':
                resume_text = extract_text_from_docx(filepath)
            else:
                with open(filepath, 'r', errors='ignore') as f:
                    resume_text = f.read()

            screening = screen_resume(resume_text, job_text,
                                      job['requirements'], job['skills'])

            candidate_name = screening.get('name', filename.rsplit('.', 1)[0])
            candidate_email = screening.get('email', '')
            candidate_id = save_candidate(candidate_name, candidate_email,
                                          filepath, resume_text)
            save_screening_result(job_id, candidate_id, screening['score'],
                                  json.dumps(screening['matched_skills']),
                                  json.dumps(screening['missing_skills']),
                                  screening['summary'])

            results.append({
                'filename': filename,
                'name': candidate_name,
                'score': screening['score'],
                'matched_skills': screening['matched_skills'],
                'missing_skills': screening['missing_skills'],
                'summary': screening['summary'],
                'recommendation': screening['recommendation']
            })

    results.sort(key=lambda x: x['score'], reverse=True)
    return jsonify({'success': True, 'results': results})


@app.route('/api/stats')
def stats():
    conn = get_db_connection()
    total_jobs = conn.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]
    total_candidates = conn.execute('SELECT COUNT(*) FROM candidates').fetchone()[0]
    total_screenings = conn.execute('SELECT COUNT(*) FROM screening_results').fetchone()[0]
    avg_score = conn.execute(
        'SELECT AVG(score) FROM screening_results').fetchone()[0] or 0
    conn.close()
    return jsonify({
        'total_jobs': total_jobs,
        'total_candidates': total_candidates,
        'total_screenings': total_screenings,
        'avg_score': round(avg_score, 1)
    })


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
