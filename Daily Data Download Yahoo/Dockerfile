# # 
# FROM python:3.10
# # 
# WORKDIR /code

# # 
# COPY ./requirements.txt /code/requirements.txt

# #
# RUN pip install --no-cache-dir --upgrade pip

# #
# RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# # 
# COPY ./ /code/app
# # 
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]

# Use the Python 3.10 base image
FROM python:3.10-slim

# Set the working directory to /code
WORKDIR /code

# Copy the requirements file into the container
COPY ./requirements.txt /code/requirements.txt

# Install and upgrade pip
RUN pip install --no-cache-dir --upgrade pip

# Install dependencies from requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Copy the contents of the current directory into /code
COPY ./ /code

# Set the command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]
