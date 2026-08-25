/* MOAQIB V6 — OPTIONAL PUSH CONFIGURATION
   ---------------------------------------------------------------
   Web/PWA:
   - This public file may contain ONLY the VAPID PUBLIC key.
   - NEVER put the VAPID private key or Supabase service-role key here.

   Android/Capacitor:
   - FCM does NOT require a client secret here.
   - google-services.json belongs at android/app/google-services.json after
     generating the Android project, and is intentionally NOT copied to www/.
   - FCM service-account credentials stay only in Supabase Edge Function secrets.
*/
window.MOAQIB_PUSH_CONFIG = {
  enabled: false,
  vapidPublicKey: '',
  subscriptionTable: 'push_subscriptions',
  functionName: 'send-reminders',
  native: {
    enabled: true,
    channelId: 'moaqib-reminders'
  }
};
