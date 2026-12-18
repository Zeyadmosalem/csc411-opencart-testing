<?php
declare(strict_types=1);

/**
 * Prints statement (line), branch and path coverage of the two white-box functions from a
 * PHPUnit coverage file (--coverage-php), plus the lines and branches no test reached.
 *
 *   php scripts/coverage-summary.php coverage/initial/coverage.cov
 *
 * Branch and path data need Xdebug (run inside the tests container: scripts/coverage.sh).
 */

require __DIR__ . '/../vendor/autoload.php';

use SebastianBergmann\CodeCoverage\Node\Directory;
use SebastianBergmann\CodeCoverage\Node\File;

const TARGETS = [
    'Opencart\Catalog\Model\Marketing\Coupon' => 'getCoupon',
    'Opencart\System\Library\Cart\Cart'      => 'getProducts',
];

$file = $argv[1] ?? '';
if (!is_file($file)) {
    fwrite(STDERR, "usage: php scripts/coverage-summary.php <coverage.cov>\n");
    exit(2);
}

/** @var \SebastianBergmann\CodeCoverage\CodeCoverage $coverage */
$coverage = require $file;
$report = $coverage->getReport();

$pct = static fn (int $hit, int $all): string => $all === 0 ? 'n/a' : sprintf('%5.1f %%', 100 * $hit / $all);

/** @return list<File> */
$filesOf = static function (Directory $dir) use (&$filesOf): array {
    $files = $dir->files();
    foreach ($dir->directories() as $sub) {
        $files = array_merge($files, $filesOf($sub));
    }

    return $files;
};

foreach ($filesOf($report) as $node) {
    foreach ($node->classesAndTraits() as $class => $info) {
        if (!isset(TARGETS[$class]) || !isset($info['methods'][TARGETS[$class]])) {
            continue;
        }

        $method = TARGETS[$class];
        $m = $info['methods'][$method];
        $short = substr($class, strrpos($class, '\\') + 1) . '::' . $method . '()';
        $path = preg_replace('#^.*?/upload/#', '', str_replace('\\', '/', $node->pathAsString()));

        echo "$short   ($path, lines {$m['startLine']}-{$m['endLine']})\n";
        printf("  statements (lines): %3d of %3d covered  %s\n", $m['executedLines'], $m['executableLines'], $pct($m['executedLines'], $m['executableLines']));
        printf("  branches:           %3d of %3d covered  %s\n", $m['executedBranches'], $m['executableBranches'], $pct($m['executedBranches'], $m['executableBranches']));
        printf("  paths:              %3d of %3d covered  %s\n", $m['executedPaths'], $m['executablePaths'], $pct($m['executedPaths'], $m['executablePaths']));

        $missed = [];
        foreach ($node->lineCoverageData() as $line => $tests) {
            if ($line >= $m['startLine'] && $line <= $m['endLine'] && $tests === []) {
                $missed[] = $line;
            }
        }
        echo '  lines never run:    ' . ($missed ? implode(', ', $missed) : 'none') . "\n";

        $function = $node->functionCoverageData()[$class . '->' . $method] ?? null;
        $branches = [];
        foreach ($function['branches'] ?? [] as $id => $branch) {
            if ($branch['hit'] === []) {
                $branches[] = sprintf('#%d (lines %d-%d)', $id, $branch['line_start'], $branch['line_end']);
            }
        }
        echo '  branches never run: ' . ($branches ? implode(', ', $branches) : 'none') . "\n\n";
    }
}
