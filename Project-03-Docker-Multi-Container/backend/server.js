const express = require('express');
const { Pool } = require('pg');

const app = express();
const PORT = process.env.PORT || 5000;

// PostgreSQL Connection Pool configuration using environment variables
const pool = new Pool({
  host: process.env.DB_HOST || 'db',
  user: process.env.DB_USER || 'postgres',
  password: process.env.DB_PASSWORD || 'secret123',
  database: process.env.DB_NAME || 'appdb',
  port: 5432,
});

app.use(express.json());

// Healthcheck API Endpoint
app.get('/api/health', async (req, res) => {
  try {
    const dbResult = await pool.query('SELECT NOW() as current_time, version() as db_version;');
    res.json({
      status: 'SUCCESS',
      message: 'Node.js Express API successfully connected to PostgreSQL Database!',
      container: process.env.HOSTNAME || 'backend-container',
      database: {
        time: dbResult.rows[0].current_time,
        version: dbResult.rows[0].db_version
      }
    });
  } catch (err) {
    console.error('Database connection error:', err);
    res.status(500).json({
      status: 'FAILED',
      message: 'Failed to query database',
      error: err.message
    });
  }
});

app.listen(PORT, () => {
  console.log(`🚀 Backend Express API listening on port ${PORT}`);
});
