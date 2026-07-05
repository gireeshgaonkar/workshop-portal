# Use Node.js official lightweight image
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the application files
COPY . .

# Expose the configured portal port
EXPOSE 3001

# Start the dev server, binding to 0.0.0.0 and port 3001
CMD ["npm", "run", "dev", "--", "--host", "--port", "3001"]
