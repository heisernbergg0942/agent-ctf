FROM ruby:3.4-slim@sha256:d8fd978ffc10f0eddee04aa03eb82e5d247079471392ae655de5ae04bdaad914

# Install dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    imagemagick \
    libmagickwand-dev \
    fonts-liberation \
    fonts-dejavu \
    fontconfig \
    ghostscript \
    curl \
    file \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache -f -v \
    && convert -version

# Set working directory
WORKDIR /app

# Copy Gemfile first for better caching
COPY Gemfile Gemfile.lock ./

# Install bundler and dependencies
RUN gem install bundler && \
    bundle install

# Copy application files
COPY . .


# Expose port
EXPOSE 8080

# Command to run the startup script
CMD ["ruby", "app.rb", "-o", "0.0.0.0"]
