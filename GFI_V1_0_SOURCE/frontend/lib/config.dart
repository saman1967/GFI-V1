class GfiConfig {
  // Android emulator: http://10.0.2.2:8000
  // Windows/local development: http://127.0.0.1:8000
  // Production: replace with your HTTPS API domain.
  static const apiBaseUrl = String.fromEnvironment(
    'GFI_API_URL',
    defaultValue: 'http://127.0.0.1:8000',
  );
}
