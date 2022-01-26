#ifndef RUNNABLE_H
#define RUNNABLE_H

/*
 * File Purpose
 *    This is an abstract class that is reusable to allow for easy defintion of a runnable function for std::thread
 */

enum ThreadSubtype : byte {
    runnable,
    sdWrite,
    memorySanity
};

enum ThreadState : byte {
    EMPTY,
    READY,
    RUNNING,
    SUSPENDED,
    ENDED
};

class Runnable {
private:
protected:
    ThreadState state = EMPTY;
	virtual void runTarget(void *arg) = 0;
public:
	virtual ~Runnable(){ state = ENDED; }

    virtual ThreadSubtype typeName() { return runnable; }

    virtual ThreadState getState() { return state; }

	static void runThread(void *arg)
	{        
		Runnable *_runnable = static_cast<Runnable*> (arg);
        _runnable->state = RUNNING;
		_runnable->runTarget(arg);
	}

};

#endif // RUNNABLE_H