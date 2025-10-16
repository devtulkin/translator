FROM node:20-alpine

WORKDIR /app

COPY package.json package.json
COPY tsconfig.json tsconfig.json
COPY next.config.mjs next.config.mjs
COPY .eslintrc.json .eslintrc.json
COPY .prettierrc .prettierrc
COPY .prettierignore .prettierignore
COPY .eslintignore .eslintignore
COPY jest.config.js jest.config.js
COPY jest.setup.ts jest.setup.ts
COPY next-env.d.ts next-env.d.ts

RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
