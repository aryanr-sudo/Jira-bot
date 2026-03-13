# JIRA PMO Bot - Teams App Manifest

This folder contains the Microsoft Teams app manifest for the JIRA PMO Bot.

## Prerequisites

- A deployed bot service (e.g., Azure Bot Service or your own hosting)
- Bot Framework registration with matching App ID
- Required icons: `color.png` and `outline.png` (96x96 and 32x32 pixels respectively)

## Steps to Use the Manifest

1. **Update Bot Configuration**:
   - Ensure the `botId` in `manifest.json` matches your Bot Framework App ID (set as `APP_ID` in your environment variables)
   - Update the `developer` information with your details
   - Modify the `name` and `description` if needed

2. **Add Required Icons**:
   - Place `color.png` (full-color icon) in this folder
   - Place `outline.png` (outline icon) in this folder
   - Icons should be in PNG format with transparent backgrounds

3. **Package the App**:
   - Create a ZIP file containing:
     - `manifest.json`
     - `color.png`
     - `outline.png`
   - Name the ZIP file appropriately (e.g., `jira-bot.zip`)

4. **Upload to Teams**:

   **Option A: Teams Developer Portal (Recommended)**
   - Go to [Teams Developer Portal](https://dev.teams.microsoft.com/)
   - Sign in with your Microsoft account
   - Click "Apps" in the left sidebar
   - Click "Import app" and upload your ZIP package
   - Review and publish the app

   **Option B: Manual Sideloading (Development)**
   - Open Teams
   - Go to Apps > Manage apps > Upload an app
   - Upload your ZIP package
   - The app will be available in your personal scope

5. **Configure Bot Endpoint**:
   - In the Developer Portal, ensure the Messaging endpoint points to your bot's URL
   - The endpoint should be: `https://your-bot-url/api/messages`

6. **Test the App**:
   - Add the app to a team or chat
   - Use commands like `@JIRA PMO Bot help` or `@JIRA PMO Bot create ticket`

## Environment Variables Required

Make sure your bot service has these environment variables set:
- `APP_ID`: Bot Framework App ID
- `APP_PASSWORD`: Bot Framework App Password
- `APP_TENANT_ID`: Azure AD Tenant ID (if applicable)

## Troubleshooting

- **Bot not responding**: Verify the messaging endpoint URL is correct and accessible
- **App not installing**: Check that all required fields in manifest.json are filled
- **Icons not displaying**: Ensure PNG format with proper dimensions and transparency

## Additional Resources

- [Microsoft Teams App Manifest Documentation](https://docs.microsoft.com/en-us/microsoftteams/platform/resources/schema/manifest-schema)
- [Bot Framework Documentation](https://docs.microsoft.com/en-us/azure/bot-service/)
- [Teams Developer Portal](https://dev.teams.microsoft.com/)