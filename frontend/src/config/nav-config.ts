import { NavItem } from '@/types';

/**
 * Doc2Deal Navigation Configuration
 */
export const navItems: NavItem[] = [
  {
    title: 'Dashboard',
    url: '/dashboard',
    icon: 'dashboard',
    isActive: false,
    shortcut: ['d', 'd'],
    items: []
  },
  {
    title: 'Deals',
    url: '/dashboard/deals',
    icon: 'product',
    isActive: true,
    shortcut: ['d', 'l'],
    items: [
      {
        title: 'All Deals',
        url: '/dashboard/deals',
        icon: 'product'
      },
      {
        title: 'Upload Document',
        url: '/dashboard/deals/upload',
        icon: 'add'
      }
    ]
  }
];
