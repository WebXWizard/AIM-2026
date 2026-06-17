const express = require('express');
const redis = require('redis');

const app = express();
const PORT = process.env.PORT || 3000;
const REDIS_URL = process.env.REDIS_URL || 'redis://localhost:6379';

// Initialize Redis Client
const client = redis.createClient({ url: REDIS_URL });

client.on('error', (err) => console.error('Redis Client Error', err));
client.on('connect', () => console.log('Successfully connected to Redis server!'));

client.connect();

// Health Check Route
app.get('/health', (req, res) => {
    res.status(200).json({ status: 'UP', service: 'NodeJS API' });
});

// Hit counter logic
app.get('/', async (req, res) => {
    try {
        let hits = await client.get('hits');
        if (!hits) {
            hits = 0;
        }
        hits = parseInt(hits) + 1;
        await client.set('hits', hits);
        res.status(200).json({
            message: 'Hello, DevOps Intern! Welcome to containerized microservices.',
            total_hits: hits,
            redis_status: 'Connected'
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});
