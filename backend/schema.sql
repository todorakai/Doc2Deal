-- Doc2Deal Supabase Schema
-- Run this in Supabase SQL Editor to create the database schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Documents table - stores uploaded PDF metadata
CREATE TABLE IF NOT EXISTS documents (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  filename TEXT NOT NULL,
  file_size INTEGER NOT NULL,
  mime_type TEXT NOT NULL DEFAULT 'application/pdf',
  storage_path TEXT,
  raw_text TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Deals table - stores extracted deal information
CREATE TABLE IF NOT EXISTS deals (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
  borrower_name TEXT NOT NULL,
  facility_type TEXT,
  loan_amount DECIMAL(20, 2) NOT NULL,
  currency TEXT NOT NULL DEFAULT 'USD',
  interest_rate JSONB NOT NULL DEFAULT '{}',
  maturity_date DATE,
  signing_date DATE,
  availability_date DATE,
  status TEXT DEFAULT 'active' CHECK (status IN ('active', 'archived')),
  ai_extracted BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Covenants table - stores covenant definitions
CREATE TABLE IF NOT EXISTS covenants (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  deal_id UUID REFERENCES deals(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  type TEXT NOT NULL CHECK (type IN ('financial', 'operational', 'reporting')),
  description TEXT,
  threshold_value DECIMAL(20, 4),
  threshold_operator TEXT CHECK (threshold_operator IN ('gte', 'lte', 'eq', 'between')),
  threshold_max DECIMAL(20, 4),
  test_frequency TEXT CHECK (test_frequency IN ('quarterly', 'annually', 'monthly', 'semi-annually')),
  next_test_date DATE,
  cure_period_days INTEGER DEFAULT 30,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Reporting dates table - stores compliance reporting deadlines
CREATE TABLE IF NOT EXISTS reporting_dates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  deal_id UUID REFERENCES deals(id) ON DELETE CASCADE,
  report_type TEXT NOT NULL,
  due_date DATE NOT NULL,
  frequency TEXT,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Covenant simulations table - tracks simulation history
CREATE TABLE IF NOT EXISTS covenant_simulations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  deal_id UUID REFERENCES deals(id) ON DELETE CASCADE,
  covenant_id UUID REFERENCES covenants(id) ON DELETE CASCADE,
  simulated_value DECIMAL(20, 4),
  result TEXT NOT NULL CHECK (result IN ('compliant', 'warning', 'breach')),
  simulated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_deals_borrower ON deals(borrower_name);
CREATE INDEX IF NOT EXISTS idx_deals_status ON deals(status);
CREATE INDEX IF NOT EXISTS idx_deals_document ON deals(document_id);
CREATE INDEX IF NOT EXISTS idx_covenants_deal ON covenants(deal_id);
CREATE INDEX IF NOT EXISTS idx_covenants_type ON covenants(type);
CREATE INDEX IF NOT EXISTS idx_reporting_dates_deal ON reporting_dates(deal_id);

-- Updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to deals table
DROP TRIGGER IF EXISTS update_deals_updated_at ON deals;
CREATE TRIGGER update_deals_updated_at
    BEFORE UPDATE ON deals
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security (RLS) - Enable for production
-- ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE deals ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE covenants ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE reporting_dates ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE covenant_simulations ENABLE ROW LEVEL SECURITY;
