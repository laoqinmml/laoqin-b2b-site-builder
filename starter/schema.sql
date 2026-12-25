-- 询盘表：D1 建库后执行
-- npx wrangler d1 execute <db> --remote --file=./schema.sql -y
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  submission_key TEXT UNIQUE,
  name TEXT,
  email TEXT,
  company TEXT,
  country TEXT,
  sport TEXT,
  message TEXT,
  page_url TEXT,
  utm_source TEXT,
  utm_medium TEXT,
  utm_campaign TEXT,
  gclid TEXT,
  fbclid TEXT,
  attachment_name TEXT,
  attachment_size INTEGER,
  lead_status TEXT NOT NULL DEFAULT 'new',
  consent_at TEXT,
  consent_text TEXT,
  user_agent TEXT,
  mail_status TEXT,
  mail_error TEXT,
  internal_mail_status TEXT NOT NULL DEFAULT 'pending',
  internal_mail_id TEXT,
  internal_mail_error TEXT,
  customer_mail_status TEXT NOT NULL DEFAULT 'pending',
  customer_mail_id TEXT,
  customer_mail_error TEXT
);

CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_leads_email ON leads (email);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads (lead_status, created_at DESC);

