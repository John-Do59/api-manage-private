import { test, expect } from '@playwright/test';

test.describe('Gestion des Inscriptions E2E', () => {
    test.beforeEach(async ({ page }) => {
        // Démarrer depuis la page d'accueil
        await page.goto('/');
        // Naviguer vers la vue Sessions via le sidebar
        await page.click('button:has-text("Sessions")');
        // Attendre que la vue Sessions soit chargée
        await page.waitForSelector('text=Planification Sessions', { timeout: 15000 });
    });

    test('devrait ouvrir la modale de gestion des inscriptions', async ({ page }) => {
        // Vérifier qu'il y a au moins une session dans la liste
        const manageButton = page.locator('button[title="Gérer les inscriptions"]').first();
        await expect(manageButton).toBeVisible({ timeout: 10000 });

        // Cliquer le bouton pour ouvrir la modale
        await manageButton.click();

        // Vérifier que le titre de la modale est visible
        await expect(page.locator('text=Gestion des Inscriptions')).toBeVisible({ timeout: 5000 });
    });

    test('devrait pouvoir inscrire un étudiant', async ({ page }) => {
        // Ouvrir la modale de la première session
        await page.locator('button[title="Gérer les inscriptions"]').first().click();
        await expect(page.locator('text=Gestion des Inscriptions')).toBeVisible({ timeout: 5000 });

        // Trouver le select dans la modale
        const select = page.locator('select').first();
        await expect(select).toBeVisible({ timeout: 10000 });

        // Attendre que les options soient chargées (le select doit avoir plus d'une option)
        await expect(async () => {
            const count = await select.locator('option').count();
            expect(count).toBeGreaterThan(1);
        }).toPass({ timeout: 10000 });

        // Sélectionner le premier étudiant disponible
        await select.selectOption({ index: 1 });

        // Cliquer sur Inscrire
        await page.click('button:has-text("Inscrire")');

        // Vérifier le message de succès
        await expect(page.locator('text=Inscription réussie')).toBeVisible({ timeout: 5000 });
    });

    test('devrait fermer la modale avec le bouton X', async ({ page }) => {
        // Ouvrir la modale
        await page.locator('button[title="Gérer les inscriptions"]').first().click();
        await expect(page.locator('text=Gestion des Inscriptions')).toBeVisible({ timeout: 5000 });

        // Fermer la modale avec le bouton X
        // On cible spécifiquement le bouton qui a le bouton X dans la modale
        const closeButton = page.locator('button:has(svg.lucide-x), button:has-text("X")').first();
        await closeButton.click({ force: true });

        // Vérifier que la modale n'est plus visible
        await expect(page.locator('text=Gestion des Inscriptions')).not.toBeVisible({ timeout: 5000 });
    });
});
