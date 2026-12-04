import { Injectable, InternalServerErrorException } from '@nestjs/common';
import { CreateGeneratedScheduledDto } from './dto/create-generated_scheduled.dto';
import { UpdateGeneratedScheduledDto } from './dto/update-generated_scheduled.dto';
import * as path from 'path';
import * as fs from 'fs';
import { spawn } from 'child_process';

@Injectable()
export class GeneratedScheduledService {
  create(createGeneratedScheduledDto: CreateGeneratedScheduledDto) {
    return 'This action adds a new generatedScheduled';
  }

  findAll() {
    return `This action returns all generatedScheduled`;
  }

  findOne(id: number) {
    return `This action returns a #${id} generatedScheduled`;
  }

  runPythonSchedulerSpecial(): Promise<any> {
    return new Promise((resolve, reject) => {
      const scriptPath = path.resolve(
        __dirname,
        '../../../python/faculty_loading_iads.py',
      );

      const pythonExe = 'C:\\Program Files\\Python314\\python.exe';

      console.log('Running Python script:', scriptPath);

      if (!fs.existsSync(scriptPath)) {
        return reject(
          new InternalServerErrorException(
            `Python script not found: ${scriptPath}`,
          ),
        );
      }

      const pythonProcess = spawn(pythonExe, ['-X', 'utf8', scriptPath], {
        env: {
          ...process.env,
          PYTHONIOENCODING: 'utf-8',
          PYTHONUTF8: '1',
        },
        windowsHide: true,
      });

      let stdoutData = '';
      let stderrData = '';

      pythonProcess.stdout.setEncoding('utf8');
      pythonProcess.stderr.setEncoding('utf8');

      pythonProcess.stdout.on('data', (data: string) => {
        stdoutData += data;
      });

      pythonProcess.stderr.on('data', (data: string) => {
        stderrData += data;
      });

      pythonProcess.on('error', (err) => {
        console.error('Failed to start Python:', err);

        reject(
          new InternalServerErrorException(
            `Failed to start Python: ${err.message}`,
          ),
        );
      });

      pythonProcess.on('close', (code) => {
        console.log('Python exit code:', code);

        if (stderrData) {
          console.error('Python stderr:', stderrData);
        }

        if (code !== 0) {
          console.error('Python stdout:', stdoutData);

          return reject(
            new InternalServerErrorException(
              stderrData || stdoutData || `Python exited with code ${code}`,
            ),
          );
        }

        const startMarker = '===JSON_START===';
        const endMarker = '===JSON_END===';

        const startIndex = stdoutData.indexOf(startMarker);

        const endIndex =
          startIndex === -1
            ? -1
            : stdoutData.indexOf(endMarker, startIndex + startMarker.length);

        if (startIndex === -1 || endIndex === -1) {
          console.error('Python output:', stdoutData);

          return reject(
            new InternalServerErrorException(
              'No JSON markers found in Python output.',
            ),
          );
        }

        const jsonString = stdoutData
          .substring(startIndex + startMarker.length, endIndex)
          .trim();

        try {
          resolve(JSON.parse(jsonString));
        } catch (err) {
          console.error('JSON parse error:', err);

          reject(
            new InternalServerErrorException(
              'Failed to parse JSON from Python output.',
            ),
          );
        }
      });
    });
  }
  /**
   * ⭐ Run Python GA Scheduler
   */

  runPythonScheduler(): Promise<any> {
    return new Promise((resolve, reject) => {
      const scriptPath = path.resolve(
        __dirname,
        '../../../python/faculty_ga_remar.py',
      );

      const pythonExe = 'C:\\Program Files\\Python314\\python.exe';

      console.log('Running Python script:', scriptPath);

      if (!fs.existsSync(scriptPath)) {
        return reject(
          new InternalServerErrorException(
            `Python script not found: ${scriptPath}`,
          ),
        );
      }

      const pythonProcess = spawn(pythonExe, ['-X', 'utf8', scriptPath], {
        env: {
          ...process.env,
          PYTHONIOENCODING: 'utf-8',
          PYTHONUTF8: '1',
        },
        windowsHide: true,
      });

      let stdoutData = '';
      let stderrData = '';

      pythonProcess.stdout.setEncoding('utf8');
      pythonProcess.stderr.setEncoding('utf8');

      pythonProcess.stdout.on('data', (data: string) => {
        stdoutData += data;
      });

      pythonProcess.stderr.on('data', (data: string) => {
        stderrData += data;
      });

      pythonProcess.on('error', (err) => {
        console.error('Failed to start Python:', err);

        reject(
          new InternalServerErrorException(
            `Failed to start Python: ${err.message}`,
          ),
        );
      });

      pythonProcess.on('close', (code) => {
        console.log('Python exit code:', code);

        if (stderrData) {
          console.error('Python stderr:', stderrData);
        }

        if (code !== 0) {
          console.error('Python stdout:', stdoutData);

          return reject(
            new InternalServerErrorException(
              stderrData || stdoutData || `Python exited with code ${code}`,
            ),
          );
        }

        const startMarker = '===JSON_START===';
        const endMarker = '===JSON_END===';

        const startIndex = stdoutData.indexOf(startMarker);

        const endIndex =
          startIndex === -1
            ? -1
            : stdoutData.indexOf(endMarker, startIndex + startMarker.length);

        if (startIndex === -1 || endIndex === -1) {
          console.error('Python output:', stdoutData);

          return reject(
            new InternalServerErrorException(
              'No JSON markers found in Python output.',
            ),
          );
        }

        const jsonString = stdoutData
          .substring(startIndex + startMarker.length, endIndex)
          .trim();

        try {
          resolve(JSON.parse(jsonString));
        } catch (err) {
          console.error('JSON parse error:', err);

          reject(
            new InternalServerErrorException(
              'Failed to parse JSON from Python output.',
            ),
          );
        }
      });
    });
  }

  /**
   * ⭐ Run Python Pre-Assessment (feasibility check — no GA run)
   */
  runPythonFeasibility(instituteId?: string, programId?: string): Promise<any> {
    return new Promise((resolve, reject) => {
      const scriptPath = path
        .resolve(__dirname, '../../../python/feasibility_check.py')
        .replace(/\\/g, '/');

      console.log('Running feasibility check:', scriptPath, {
        instituteId,
        programId,
      });

      const scriptArgs = [scriptPath];
      if (instituteId) scriptArgs.push(`--institute_id=${instituteId}`);
      if (programId) scriptArgs.push(`--program_id=${programId}`);

      // Run the actual Python script
      const pythonProcess = spawn(
        'C:\\Program Files\\Python314\\python.exe',
        scriptArgs,
      );

      let stdoutData = '';
      let stderrData = '';

      pythonProcess.stdout.on('data', (data) => {
        stdoutData += data.toString();
      });

      pythonProcess.stderr.on('data', (data) => {
        stderrData += data.toString();
      });

      pythonProcess.on('error', (err) => {
        console.error('Failed to start Python process:', err);
        reject(
          new InternalServerErrorException(
            `Failed to start Python process: ${err.message}`,
          ),
        );
      });

      pythonProcess.on('close', (code) => {
        console.log('========== PYTHON STDOUT ==========');
        console.log(stdoutData);

        console.log('========== PYTHON STDERR ==========');
        console.log(stderrData);

        console.log('Exit code:', code);

        if (code !== 0) {
          return reject(
            new InternalServerErrorException(
              stderrData || stdoutData || `Python exited with code ${code}`,
            ),
          );
        }

        const startMarker = '===JSON_START===';
        const endMarker = '===JSON_END===';

        const startIndex = stdoutData.indexOf(startMarker);
        const endIndex = stdoutData.indexOf(endMarker);

        if (startIndex === -1 || endIndex === -1) {
          console.error('JSON markers not found.');
          console.error('STDOUT:', stdoutData);
          console.error('STDERR:', stderrData);

          return reject(
            new InternalServerErrorException(
              'No JSON markers in pre-assessment output.',
            ),
          );
        }

        try {
          const jsonString = stdoutData
            .substring(startIndex + startMarker.length, endIndex)
            .trim();

          const report = JSON.parse(jsonString);

          resolve(report);
        } catch (err) {
          console.error('Feasibility JSON parse error:', err);
          reject(
            new InternalServerErrorException(
              'Failed to parse pre-assessment JSON.',
            ),
          );
        }
      });
    });
  }
  /**
   * ⭐ Read faculty loading JSON file
   */
  getFacultyLoadingFromFile() {
    try {
      const basePath = path.resolve(
        process.cwd(),
        'src',
        'generated_scheduled',
        'json_output',
      );

      const regularPath = path.join(basePath, 'faculty_loading.json');
      const weekendPath = path.join(basePath, 'weekend_schedule_masteral.json');

      const regular = JSON.parse(fs.readFileSync(regularPath, 'utf8'));

      const weekend = JSON.parse(fs.readFileSync(weekendPath, 'utf8'));

      return {
        faculty_loading: regular,
        weekend_schedule_masteral: weekend,
      };
    } catch (error) {
      console.error('Error reading generated JSON files:', error);

      throw new InternalServerErrorException(
        'Failed to read generated schedule JSON files.',
      );
    }
  }

  update(id: number, updateGeneratedScheduledDto: UpdateGeneratedScheduledDto) {
    return `This action updates a #${id} generatedScheduled`;
  }

  remove(id: number) {
    return `This action removes a #${id} generatedScheduled`;
  }
}
