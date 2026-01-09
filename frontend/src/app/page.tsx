'use client';

import Link from 'next/link';
import { useAuth } from '@clerk/nextjs';
import {
  IconFileText,
  IconChartBar,
  IconBell,
  IconDownload,
  IconArrowRight,
  IconCheck,
  IconSparkles
} from '@tabler/icons-react';
import { Button } from '@/components/ui/button';

export default function LandingPage() {
  const { isSignedIn } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-b from-background via-background to-muted/20">
      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 border-b bg-background/80 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
                <IconFileText className="w-5 h-5 text-primary-foreground" />
              </div>
              <span className="text-xl font-bold">Doc2Deal</span>
            </div>
            <div className="flex items-center gap-4">
              {isSignedIn ? (
                <Link href="/dashboard">
                  <Button>Go to Dashboard</Button>
                </Link>
              ) : (
                <>
                  <Link href="/auth/sign-in">
                    <Button variant="ghost">Sign In</Button>
                  </Link>
                  <Link href="/auth/sign-up">
                    <Button>Get Started</Button>
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-medium mb-8">
            <IconSparkles className="w-4 h-4" />
            AI-Powered Loan Document Analysis
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight mb-6">
            Transform Loan Agreements into
            <span className="block text-primary mt-2">Structured Deals</span>
          </h1>

          <p className="text-xl text-muted-foreground max-w-3xl mx-auto mb-10">
            Upload your LMA-style loan documents and let AI extract deal terms,
            covenants, and reporting requirements in seconds. Monitor compliance
            and export trade packs effortlessly.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/auth/sign-up">
              <Button size="lg" className="text-lg px-8 h-12">
                Start Free Trial
                <IconArrowRight className="ml-2 w-5 h-5" />
              </Button>
            </Link>
            <Link href="/auth/sign-in">
              <Button size="lg" variant="outline" className="text-lg px-8 h-12">
                View Demo
              </Button>
            </Link>
          </div>

          {/* Hero Image/Preview */}
          <div className="mt-16 relative">
            <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent z-10 pointer-events-none" />
            <div className="rounded-xl border bg-card shadow-2xl overflow-hidden max-w-5xl mx-auto">
              <div className="bg-muted/50 px-4 py-3 border-b flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-red-500" />
                <div className="w-3 h-3 rounded-full bg-yellow-500" />
                <div className="w-3 h-3 rounded-full bg-green-500" />
                <span className="ml-4 text-sm text-muted-foreground">Doc2Deal Dashboard</span>
              </div>
              <div className="p-6 bg-gradient-to-br from-card to-muted/30">
                <div className="grid grid-cols-3 gap-4 mb-6">
                  <div className="bg-background rounded-lg p-4 border">
                    <div className="text-2xl font-bold text-primary">$125M</div>
                    <div className="text-sm text-muted-foreground">Total Facility</div>
                  </div>
                  <div className="bg-background rounded-lg p-4 border">
                    <div className="text-2xl font-bold text-green-500">12</div>
                    <div className="text-sm text-muted-foreground">Active Deals</div>
                  </div>
                  <div className="bg-background rounded-lg p-4 border">
                    <div className="text-2xl font-bold text-orange-500">3</div>
                    <div className="text-sm text-muted-foreground">Pending Reviews</div>
                  </div>
                </div>
                <div className="bg-background rounded-lg p-4 border">
                  <div className="flex items-center justify-between mb-4">
                    <span className="font-medium">Recent Extractions</span>
                    <span className="text-sm text-primary">View All</span>
                  </div>
                  <div className="space-y-3">
                    {['Skyline Properties LLC', 'Meridian Holdings', 'Atlas Capital'].map((name, i) => (
                      <div key={i} className="flex items-center justify-between py-2 border-b last:border-0">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded bg-primary/10 flex items-center justify-center">
                            <IconFileText className="w-4 h-4 text-primary" />
                          </div>
                          <div>
                            <div className="font-medium text-sm">{name}</div>
                            <div className="text-xs text-muted-foreground">Term Loan • GBP 75M</div>
                          </div>
                        </div>
                        <span className="text-xs px-2 py-1 rounded-full bg-green-500/10 text-green-500">Extracted</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-muted/30">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold mb-4">
              Everything You Need for Deal Management
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              From document upload to compliance monitoring, Doc2Deal streamlines
              your entire loan management workflow.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {[
              {
                icon: IconFileText,
                title: 'Smart Extraction',
                description: 'AI-powered parsing of LMA-style loan agreements with 95%+ accuracy'
              },
              {
                icon: IconChartBar,
                title: 'Covenant Tracking',
                description: 'Monitor financial covenants with real-time compliance status'
              },
              {
                icon: IconBell,
                title: 'Alert System',
                description: 'Get notified before covenant breaches and reporting deadlines'
              },
              {
                icon: IconDownload,
                title: 'Trade Pack Export',
                description: 'Generate professional PDF and CSV exports in one click'
              }
            ].map((feature, i) => (
              <div key={i} className="bg-card rounded-xl p-6 border hover:shadow-lg transition-shadow">
                <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-primary" />
                </div>
                <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                <p className="text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold mb-4">
              How It Works
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Three simple steps to transform your loan documents into actionable data.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                step: '01',
                title: 'Upload Document',
                description: 'Drag and drop your PDF or TXT loan agreement into the platform'
              },
              {
                step: '02',
                title: 'AI Extraction',
                description: 'Our AI analyzes the document and extracts all key deal terms'
              },
              {
                step: '03',
                title: 'Monitor & Export',
                description: 'Track covenants, set alerts, and export professional trade packs'
              }
            ].map((item, i) => (
              <div key={i} className="relative">
                <div className="text-6xl font-bold text-primary/10 mb-4">{item.step}</div>
                <h3 className="text-xl font-semibold mb-2">{item.title}</h3>
                <p className="text-muted-foreground">{item.description}</p>
                {i < 2 && (
                  <div className="hidden md:block absolute top-8 right-0 translate-x-1/2">
                    <IconArrowRight className="w-6 h-6 text-muted-foreground/30" />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing/CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-primary text-primary-foreground">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Ready to Streamline Your Deal Management?
          </h2>
          <p className="text-lg opacity-90 mb-8">
            Join hundreds of financial professionals who trust Doc2Deal for their loan document processing.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
            <Link href="/auth/sign-up">
              <Button size="lg" variant="secondary" className="text-lg px-8 h-12">
                Start Free Trial
                <IconArrowRight className="ml-2 w-5 h-5" />
              </Button>
            </Link>
          </div>

          <div className="flex flex-wrap justify-center gap-x-8 gap-y-4 text-sm opacity-80">
            {['No credit card required', '14-day free trial', 'Cancel anytime'].map((item, i) => (
              <div key={i} className="flex items-center gap-2">
                <IconCheck className="w-4 h-4" />
                {item}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-4 sm:px-6 lg:px-8 border-t">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
                <IconFileText className="w-5 h-5 text-primary-foreground" />
              </div>
              <span className="text-xl font-bold">Doc2Deal</span>
            </div>
            <p className="text-sm text-muted-foreground">
              © {new Date().getFullYear()} Doc2Deal. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
