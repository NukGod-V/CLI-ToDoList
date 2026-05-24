import click
from database.connection import engine, Base, get_session
from models import Task


@click.group()
def tasks():
    """A professional CLI Task Manager."""
    pass


@tasks.command()
def init():
    """Initialize the SQLite database."""
    click.echo("Creating database tables...")
    Base.metadata.create_all(engine)
    click.secho("Database initialized successfully!", fg="green")


@tasks.command()
def ping():
    """Health check for the CLI."""
    click.secho("System Status: Green. CLI is operational.", fg="green")


# --- NEW COMMANDS BELOW ---

@tasks.command()
@click.argument('title')
@click.option('-d', '--desc', default=None, help="Optional description for the task.")
def add(title, desc):
    """Add a new task to the database."""
    session = get_session()
    try:
        new_task = Task(title=title, description=desc)
        session.add(new_task)
        session.commit()
        click.secho(f"Success! Added task: '{title}'", fg="green")
    except Exception as e:
        session.rollback()
        click.secho(f"Database error: {str(e)}", fg="red")
    finally:
        session.close()


@tasks.command(name="list")
@click.option('-a', '--all', 'show_all', is_flag=True, help="Show all tasks, including completed ones.")
def list_tasks(show_all):
    """List out tasks."""
    session = get_session()
    try:
        query = session.query(Task)

        # Filter out completed tasks unless the user asks for --all
        if not show_all:
            query = query.filter_by(is_completed=False)

        tasks_list = query.all()

        if not tasks_list:
            click.secho("No tasks found. You are all caught up!", fg="cyan")
            return

        click.echo("\n--- Your Tasks ---")
        for task in tasks_list:
            status_box = "[X]" if task.is_completed else "[ ]"
            color = "bright_black" if task.is_completed else "white"
            click.secho(f"{task.id} | {status_box} {task.title}", fg=color)
            if task.description:
                click.secho(f"      -> {task.description}", fg="bright_black")
        click.echo("------------------\n")

    finally:
        session.close()


@tasks.command()
@click.argument('task_id', type=int)
def complete(task_id):
    """Mark a task as completed."""
    session = get_session()
    try:
        # SQLAlchemy 2.0 syntax to get a record by Primary Key
        task = session.get(Task, task_id)

        if not task:
            click.secho(f"Error: Task #{task_id} does not exist.", fg="red")
            return

        if task.is_completed:
            click.secho(f"Task #{task_id} is already completed!", fg="yellow")
            return

        task.is_completed = True
        session.commit()
        click.secho(f"Success! Task #{task_id} marked as completed.", fg="green")
    except Exception as e:
        session.rollback()
        click.secho(f"Database error: {str(e)}", fg="red")
    finally:
        session.close()


@tasks.command()
@click.argument('task_id', type=int)
def delete(task_id):
    """Permanently delete a task."""
    session = get_session()
    try:
        task = session.get(Task, task_id)

        if not task:
            click.secho(f"Error: Task #{task_id} does not exist.", fg="red")
            return

        session.delete(task)
        session.commit()
        click.secho(f"Task #{task_id} has been deleted.", fg="green")
    except Exception as e:
        session.rollback()
        click.secho(f"Database error: {str(e)}", fg="red")
    finally:
        session.close()

if __name__ == "__main__":
    tasks()