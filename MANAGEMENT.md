# Body of Christ Church
## Website Management System v1.0

### Installation

From the website project directory:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    npm ci

### Launch

    source .venv/bin/activate
    python manage.py

### Management Options

1. Manage events
2. Manage announcements
3. Manage gallery photographs
4. Manage blog articles
5. Manage resources
6. Run website validation and npm audit
7. Preview website locally
8. Check Git status
9. Publish staged website changes
10. Create website backup
11. Restore files from a backup
12. Manage website images
0. Exit

### Content Management

- Provide English, French and Swahili translations.
- Use Central Time for church events.
- Review content before confirming changes.
- Obtain permission before publishing church photographs.
- Existing events and announcements can be edited.
- Gallery, blog and resource management supports
  entries created through the management application.
- Saving changes locally does not publish them.

### Image Management

Select option 12 to:

1. Audit website images.
2. View image storage statistics.
3. Optimize new images.
4. Archive potentially unused images.
5. List archived images.
6. Restore archived images.

Gallery uploads are optimized automatically.

Standalone optimization creates WebP images without
automatically adding them to website pages.

Review potentially unused images before archiving.
Original images are stored outside the repository.
Restoration preserves the archived copy.

### Automatic Translation

Content can be entered manually in all three languages
or automatically translated from English, French or Swahili.

The translation engine runs locally using Argos Translate.

Review generated translations before approving them.

See translation/README.md for installation instructions.

### Local Preview

Select option 7 and open:

http://127.0.0.1:8000

Press Ctrl+C to stop the preview.

### Automated Testing

    python3 tests/test_management.py
    python3 tests/test_website.py
    python3 tests/test_translations.py
    python3 tests/test_security.py
    npm audit

### Backups and Recovery

The application creates backups before content changes.
Backups are stored outside the website repository.

Use option 10 to create a manual backup.
Use option 11 to restore backed-up files.

Review restored content before publishing.

### Publishing

1. Review changes using git status and git diff.
2. Stage only approved files.
3. Run validation tests.
4. Select option 9 to publish staged changes.
5. Verify GitHub Actions completes successfully.
6. Verify the live website.

### Security

Never commit passwords, private keys or API credentials.
Keep the YouTube API key in GitHub repository secrets.

### Maintenance

Weekly:
- Review upcoming events and announcements.

Monthly:
- Review dependencies and security.
- Check links and create an independent backup.

Quarterly:
- Review accessibility and performance.

### Website

https://aluleam.github.io/BodyChristChurch/

### Repository

https://github.com/aluleam/BodyChristChurch

### GitHub Actions

https://github.com/aluleam/BodyChristChurch/actions
