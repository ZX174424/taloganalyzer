import click

@click.command()
@click.option('--log', type=click.Path(exists=True), help='Path to UE log file')
@click.option('--batch', type=click.Path(exists=True, file_okay=False, dir_okay=True), help='Path to folder containing multiple log files')
@click.option('--carrier', type=click.Choice(['att', 'tmobile'], case_sensitive=False), help='Target carrier profile: att, tmobile')
@click.option('--rat', type=click.Choice(['lte', 'nr', 'nsa', 'ims'], case_sensitive=False), help='Radio access technology: lte, nr, nsa, ims (SIP/VoLTE)')
@click.option('--spec', type=str, help='Specific 3GPP spec to validate against (e.g., TS_36.331)')
@click.option('--report', type=click.Choice(['pdf', 'docx', 'html', 'json'], case_sensitive=False), help='Output report format: pdf, docx, html, json')
@click.option('--output', type=click.Path(), help='Output file or folder path')
@click.option('--compare', nargs=2, type=click.Path(exists=True), help='Two log files to diff against each other')
@click.option('--verbose', is_flag=True, help='Show full log parsing details')
def cli(log, batch, carrier, rat, spec, report, output, compare, verbose):
    """TALogAnalyzer - A CLI tool for analyzing wireless protocol test logs."""
    if verbose:
        click.echo("Verbose mode enabled.")
    
    if compare:
        click.echo(f"Comparing {compare[0]} and {compare[1]}...")
    elif batch:
        click.echo(f"Processing batch logs in {batch}...")
    elif log:
        click.echo(f"Analyzing log file: {log}...")
        try:
            from taloganalyzer.parsers import parse_log
            from taloganalyzer.analyzers import analyze_events
            
            # 1. Parse log into events
            events = parse_log(log)
            click.echo(f"Parsed {len(events)} events.")
            if verbose:
                for event in events:
                    click.echo(event)
                    
            # 2. Analyze events for findings
            findings = analyze_events(events, carrier=carrier, rat=rat, spec=spec)
            
            # 3. Quick print out of findings
            click.echo("\n--- Analysis Findings ---")
            for finding in findings:
                click.echo(f"[{finding['level']}] {finding['title']}")
                click.echo(f"  Info: {finding['description']}")
                click.echo(f"  Ref:  {finding['ref']}")
            
            # 4. Generate Report (if requested constraint)
            if report and output:
                from taloganalyzer.reporters import generate_report
                click.echo(f"\nGenerating {report.upper()} report...")
                generate_report(findings, format_type=report, output_path=output, events=events)
            elif report and not output:
                 click.echo("\nWarning: --report specified but --output path is missing. Skipping report generation.", err=True)
                
        except Exception as e:
            click.echo(f"Error parsing log: {e}", err=True)
    else:
        click.echo("Please provide a log file, batch directory, or files to compare.")
        click.echo(click.get_current_context().get_help())

if __name__ == '__main__':
    cli()
