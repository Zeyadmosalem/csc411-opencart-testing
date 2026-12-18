<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles\Selftest;

use CSC411\Tests\Doubles\CatalogFixture;
use CSC411\Tests\Doubles\FakeCustomer;
use CSC411\Tests\Doubles\FakeLanguage;
use CSC411\Tests\Doubles\FakeLoader;
use CSC411\Tests\Doubles\FakeSession;
use CSC411\Tests\Doubles\StubModel;
use Opencart\System\Engine\Registry;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\TestCase;

#[CoversClass(FakeCustomer::class)]
#[CoversClass(FakeLanguage::class)]
#[CoversClass(FakeLoader::class)]
#[CoversClass(FakeSession::class)]
#[CoversClass(StubModel::class)]
#[CoversClass(CatalogFixture::class)]
final class FakeCollaboratorsTest extends TestCase
{
    public function testGuestAndLoggedInCustomer(): void
    {
        $guest = FakeCustomer::guest();
        $customer = FakeCustomer::loggedIn(1000, 2);

        self::assertFalse($guest->isLogged());
        self::assertSame(0, $guest->getId());
        self::assertTrue($customer->isLogged());
        self::assertSame(1000, $customer->getId());
        self::assertSame(2, $customer->getGroupId());

        $customer->logout();
        self::assertFalse($customer->isLogged());
        self::assertSame(0, $customer->getGroupId(), 'the real logout() also resets the group to 0');
    }

    public function testLoggedInNeedsAPositiveId(): void
    {
        $this->expectException(\InvalidArgumentException::class);

        FakeCustomer::loggedIn(0);
    }

    public function testLoginOnlyWithAcceptedCredentials(): void
    {
        $customer = FakeCustomer::guest()->acceptLogin('test.customer@example.com', 'Test@1234', 1000);

        self::assertFalse($customer->login('test.customer@example.com', 'wrong'));
        self::assertTrue($customer->login('TEST.customer@example.com', 'Test@1234'));
        self::assertSame(1000, $customer->getId());
        self::assertCount(2, $customer->loginAttempts());
    }

    public function testLoaderPutsTheProvidedModelUnderOpenCartsRegistryKey(): void
    {
        $registry = new Registry();
        $stub = new StubModel(['getProduct' => ['product_id' => 1]]);
        $loader = (new FakeLoader($registry))->provide('catalog/product', $stub);

        $loader->model('catalog/product');

        self::assertSame($stub, $registry->get('model_catalog_product'));
        self::assertSame(['catalog/product'], $loader->loadedModels());
    }

    public function testLoaderFailsLoudlyForAModelTheTestDidNotProvide(): void
    {
        $this->expectException(\LogicException::class);
        $this->expectExceptionMessage("provide('catalog/product'");

        (new FakeLoader(new Registry()))->model('catalog/product');
    }

    public function testStubModelAnswersAndRecords(): void
    {
        $stub = new StubModel(['getTotalCategoriesByCategoryId' => fn (int $p, int $c) => $c === 28 ? 1 : 0]);

        self::assertSame(1, $stub->getTotalCategoriesByCategoryId(1002, 28));
        self::assertSame(0, $stub->getTotalCategoriesByCategoryId(1002, 25));
        self::assertSame([[1002, 28], [1002, 25]], $stub->callsTo('getTotalCategoriesByCategoryId'));

        $this->expectException(\LogicException::class);
        $stub->getProduct(1);
    }

    public function testLoaderStoresProvidedStringsInTheLanguageWithPrefix(): void
    {
        $f = CatalogFixture::create();
        $f->load->provideLanguage('extension/opencart/total/coupon', ['text_coupon' => 'Coupon (%s)']);

        $out = $f->load->language('extension/opencart/total/coupon', 'coupon');

        self::assertSame(['coupon_text_coupon' => 'Coupon (%s)'], $out);
        self::assertSame('Coupon (%s)', $f->language->get('coupon_text_coupon'));
        self::assertSame('missing_key', $f->language->get('missing_key'), 'unknown keys come back as the key');
    }

    public function testSessionKeepsData(): void
    {
        $session = new FakeSession('abc', ['x' => 1]);
        $session->data['customer_id'] = 1000;

        self::assertSame('abc', $session->getId());
        self::assertSame(['x' => 1, 'customer_id' => 1000], $session->data);
    }

    public function testFixtureWiresEveryDoubleIntoARealRegistry(): void
    {
        $f = CatalogFixture::create(['config_tax' => 0]);

        self::assertInstanceOf(Registry::class, $f->registry);
        foreach (['db', 'config', 'session', 'customer', 'cart', 'tax', 'load', 'weight', 'language'] as $key) {
            self::assertTrue($f->registry->has($key), "registry key $key");
        }
        self::assertSame(0, $f->config->get('config_tax'));
        self::assertSame(1, $f->config->get('config_language_id'));

        $customer = $f->loginAs(1000);
        self::assertSame($customer, $f->registry->get('customer'));
        self::assertSame(1000, $f->session->data['customer_id']);
    }
}
