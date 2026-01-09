import type { InfobarContent } from '@/components/ui/infobar';

/**
 * Doc2Deal Info Content Configuration
 */
export const dealsInfoContent: InfobarContent = {
  title: 'Deal Management',
  sections: [
    {
      title: 'Overview',
      description:
        'Doc2Deal transforms LMA-style loan agreements into structured deal data. Upload PDF documents to extract key terms, monitor covenants, and generate trade packs for secondary trading.',
      links: []
    },
    {
      title: 'Uploading Documents',
      description:
        'Upload loan agreement PDFs or paste text directly. Our AI-powered extraction identifies loan amounts, rates, maturities, covenants, and reporting requirements automatically.',
      links: []
    },
    {
      title: 'Covenant Monitoring',
      description:
        'Track covenant compliance with automated breach detection. Simulate financial scenarios to test covenant headroom and receive remediation suggestions.',
      links: []
    },
    {
      title: 'Trade Pack Export',
      description:
        'Generate standardized trade packs for secondary trading and settlement. Export as CSV or PDF with all essential deal information.',
      links: []
    }
  ]
};
