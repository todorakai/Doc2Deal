// Doc2Deal constants
export const APP_NAME = 'Doc2Deal';
export const APP_DESCRIPTION = 'Loan Agreement → Structured Deal + Covenant Monitor';

export const SUPPORTED_CURRENCIES = ['USD', 'EUR', 'GBP', 'CHF'];

export const COVENANT_TYPES = ['financial', 'operational', 'reporting'] as const;

export const TEST_FREQUENCIES = ['quarterly', 'annually', 'monthly', 'semi-annually'] as const;

export const THRESHOLD_OPERATORS = {
  gte: '≥',
  lte: '≤',
  eq: '=',
  between: 'between'
} as const;
