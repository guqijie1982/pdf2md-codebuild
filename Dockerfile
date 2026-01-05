FROM public.ecr.aws/lambda/python:3.10

RUN yum update -y && \
    yum install -y gcc libjpeg-devel zlib-devel freetype-devel lcms2-devel openjpeg-devel tcl-devel tk-devel && \
    pip install --upgrade pip

RUN pip install "marker-pdf[all]==0.4.0" boto3

COPY lambda_function.py ${LAMBDA_TASK_ROOT}

CMD ["lambda_function.lambda_handler"]
