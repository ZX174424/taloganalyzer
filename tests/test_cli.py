import pytest
from click.testing import CliRunner
from taloganalyzer.main import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert 'TALogAnalyzer - A CLI tool for analyzing wireless protocol test logs.' in result.output
    assert '--log' in result.output
    assert '--batch' in result.output
    assert '--carrier' in result.output

def test_cli_no_args():
    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert 'Please provide a log file, batch directory, or files to compare.' in result.output

def test_cli_log(tmp_path):
    log_file = tmp_path / "test.dlf"
    log_file.write_text("dummy content")
    
    runner = CliRunner()
    result = runner.invoke(cli, ['--log', str(log_file)])
    assert result.exit_code == 0
    assert f"Analyzing log file: {log_file}..." in result.output
