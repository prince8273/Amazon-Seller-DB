const express = require('express');
const router = express.Router();
const db = require('../database/db');

// Get all tables
router.get('/tables', async (req, res) => {
  try {
    const tables = await db.all(`
      SELECT name FROM sqlite_master 
      WHERE type='table' 
      ORDER BY name
    `);
    res.json(tables);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get table data
router.get('/table/:tableName', async (req, res) => {
  try {
    const { tableName } = req.params;
    const limit = req.query.limit || 100;
    const data = await db.all(`SELECT * FROM ${tableName} LIMIT ?`, [limit]);
    res.json(data);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get table schema
router.get('/schema/:tableName', async (req, res) => {
  try {
    const { tableName } = req.params;
    const schema = await db.all(`PRAGMA table_info(${tableName})`);
    res.json(schema);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;
