const express = require('express');
const app = express();
const PORT = process.env.PORT || 8080;

app.get('/health', (req, res) => {
    res.status(200).json({ status: 'HEALTHY', provider: 'GitHub Actions Runner' });
});

app.get('/', (req, res) => {
    res.send('<h1>Hello, DevOps Intern! App deployed successfully via GitHub Actions.</h1>');
});

app.listen(PORT, () => {
    console.log(`Application listening on port ${PORT}`);
});
