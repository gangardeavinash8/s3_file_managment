from flask import Flask, render_template, request, redirect, url_for, flash
import boto3
from botocore.exceptions import ClientError

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Initialize S3 client
s3 = boto3.client('s3')

# ----------------- INDEX -----------------
# Create bucket
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        bucket_name = request.form['bucket_name']
        try:
            region = s3.meta.region_name  # current region
            if region == 'us-east-1':
                s3.create_bucket(Bucket=bucket_name)
            else:
                s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            flash(f"Bucket '{bucket_name}' created successfully!", "success")
        except ClientError as e:
            flash(str(e), "danger")
        return redirect(url_for('index'))

    # List buckets
    response = s3.list_buckets()
    buckets = response.get('Buckets', [])
    return render_template('index.html', buckets=buckets)

# Delete bucket
@app.route('/delete_bucket/<bucket_name>', methods=['POST'])
def delete_bucket(bucket_name):
    try:
        # Delete all objects first
        response = s3.list_objects_v2(Bucket=bucket_name)
        for obj in response.get('Contents', []):
            s3.delete_object(Bucket=bucket_name, Key=obj['Key'])
        s3.delete_bucket(Bucket=bucket_name)
        flash(f"Bucket '{bucket_name}' deleted successfully!", "success")
    except ClientError as e:
        flash(str(e), "danger")
    return redirect(url_for('index'))

# ----------------- BUCKET -----------------
@app.route('/bucket/<bucket_name>', methods=['GET', 'POST'])
def bucket(bucket_name):
    # List objects
    objects = s3.list_objects_v2(Bucket=bucket_name).get('Contents', [])
    return render_template('bucket.html', bucket_name=bucket_name, objects=objects)

# Upload file
@app.route('/upload_file/<bucket_name>', methods=['POST'])
def upload_file(bucket_name):
    file = request.files['file']
    if file:
        s3.upload_fileobj(file, bucket_name, file.filename)
        flash(f"File '{file.filename}' uploaded successfully!", "success")
    return redirect(url_for('bucket', bucket_name=bucket_name))

# Delete file
@app.route('/delete_file/<bucket_name>/<path:key>', methods=['POST'])
def delete_file(bucket_name, key):
    s3.delete_object(Bucket=bucket_name, Key=key)
    flash(f"File '{key}' deleted successfully!", "success")
    return redirect(url_for('bucket', bucket_name=bucket_name))

# Create folder
@app.route('/create_folder/<bucket_name>', methods=['POST'])
def create_folder(bucket_name):
    folder_name = request.form['folder_name']
    if not folder_name.endswith('/'):
        folder_name += '/'
    s3.put_object(Bucket=bucket_name, Key=folder_name)
    flash(f"Folder '{folder_name}' created!", "success")
    return redirect(url_for('bucket', bucket_name=bucket_name))

# Copy file
@app.route('/copy_file', methods=['POST'])
def copy_file():
    source_bucket = request.form['source_bucket']
    source_key = request.form['source_key']
    dest_bucket = request.form['dest_bucket']
    dest_key = request.form['dest_key']
    copy_source = {'Bucket': source_bucket, 'Key': source_key}
    s3.copy_object(CopySource=copy_source, Bucket=dest_bucket, Key=dest_key)
    flash(f"File copied to '{dest_bucket}/{dest_key}'!", "success")
    return redirect(url_for('bucket', bucket_name=source_bucket))

# Move file
@app.route('/move_file', methods=['POST'])
def move_file():
    source_bucket = request.form['source_bucket']
    source_key = request.form['source_key']
    dest_bucket = request.form['dest_bucket']
    dest_key = request.form['dest_key']
    copy_source = {'Bucket': source_bucket, 'Key': source_key}
    s3.copy_object(CopySource=copy_source, Bucket=dest_bucket, Key=dest_key)
    s3.delete_object(Bucket=source_bucket, Key=source_key)
    flash(f"File moved to '{dest_bucket}/{dest_key}'!", "success")
    return redirect(url_for('bucket', bucket_name=source_bucket))

if __name__ == '__main__':
    app.run(debug=True)
