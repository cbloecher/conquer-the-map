FROM node:22-slim
WORKDIR /web
COPY package*.json ./
RUN npm ci
COPY . .
CMD ["npm","run","dev","--","--host","0.0.0.0"]
