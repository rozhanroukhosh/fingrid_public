FROM huggingface/transformers-pytorch-gpu
RUN apt-get update && \
    apt-get install -y python3 python3-pip python3-venv git curl nodejs npm fish && \
    rm -rf /var/lib/apt/lists/*
RUN pip3 install uv && npm install -g gitmoji-cli