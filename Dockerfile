From python:3.11-slim

WORKDIR /app

COPY requirements.txt . 

RUN pip install --no-cache  -r requirements.txt

#  RUN source venv/bin/activate

COPY . .

EXPOSE  5000

CMD ["python3" , "app.py" ]