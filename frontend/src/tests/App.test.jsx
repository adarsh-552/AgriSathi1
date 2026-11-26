import { describe, expect, it } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import i18n from '../i18n';
import App from '../App';
import { formatINR, isSafeHttpUrl, pickLang } from '../utils/formatters';

describe('AgriSathi Frontend Utilities & UI', () => {
  it('formats INR currency and validates safe HTTP URLs', () => {
    expect(formatINR('2380.00')).toContain('2,380');
    expect(isSafeHttpUrl('https://pmkisan.gov.in/')).toBe(true);
    expect(isSafeHttpUrl('javascript:alert(1)')).toBe(false);
    expect(pickLang({ name_en: 'Paddy', name_te: 'వరి' }, 'name', 'te')).toBe('వరి');
  });

  it('switches language between English and Telugu on LoginPage', async () => {
    await i18n.changeLanguage('en');
    render(<App />);
    expect(await screen.findByText(/Sign in to AgriSathi/i)).toBeTruthy();

    const teButton = screen.getByRole('button', { name: 'తెలుగు' });
    fireEvent.click(teButton);
    expect(await screen.findByText(/అగ్రిసాథిలోకి సైన్ ఇన్ చేయండి/i)).toBeTruthy();
  });
});
