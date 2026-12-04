import { Injectable, BadRequestException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';

import { FinalGeneratedSpecialScheduled } from './entities/final_generated_special_scheduled.entity';
import { CreateFinalGeneratedSpecialScheduledDto } from './dto/create-final_generated_special_scheduled.dto';
import { UpdateFinalGeneratedSpecialScheduledDto } from './dto/update-final_generated_special_scheduled.dto';

@Injectable()
export class FinalGeneratedSpecialScheduledService {
  constructor(
    @InjectRepository(FinalGeneratedSpecialScheduled)
    private readonly scheduleRepo: Repository<FinalGeneratedSpecialScheduled>,
  ) {}

  // Save a single special schedule
  async create(createDto: CreateFinalGeneratedSpecialScheduledDto) {
    const schedule = this.scheduleRepo.create(createDto);
    return await this.scheduleRepo.save(schedule);
  }

  // Save multiple special schedules at once
  async createMany(
    createDtos: CreateFinalGeneratedSpecialScheduledDto[],
    override = false,
  ) {
    if (!Array.isArray(createDtos) || !createDtos.length) {
      return {
        success: false,
        message: 'No schedules provided',
      };
    }

    const { school_year, semester } = createDtos[0];

    // Check existing special schedules
    const existingCount = await this.scheduleRepo.count({
      where: {
        school_year,
        semester,
      },
    });

    // Existing records found and override is disabled
    if (existingCount > 0 && !override) {
      return {
        exists: true,
        school_year,
        semester,
      };
    }

    // Delete existing records before replacing them
    if (existingCount > 0 && override) {
      await this.scheduleRepo.delete({
        school_year,
        semester,
      });
    }

    // Save new special schedules
    const schedules = this.scheduleRepo.create(createDtos);

    await this.scheduleRepo.save(schedules);

    return {
      success: true,
      message: 'Special schedules saved successfully',
    };
  }

  // Save manually created special schedules
  async createManualMany(
    createDtos: CreateFinalGeneratedSpecialScheduledDto[],
  ) {
    if (!Array.isArray(createDtos) || !createDtos.length) {
      throw new BadRequestException('No schedules provided');
    }

    const schedules = this.scheduleRepo.create(createDtos);

    return await this.scheduleRepo.save(schedules);
  }

  // Get all special schedules
  findAll() {
    return this.scheduleRepo.find();
  }

  // Get one special schedule
  findOne(id: number) {
    return this.scheduleRepo.findOneBy({ id });
  }

  // Update special schedule
  async update(id: number, updateDto: UpdateFinalGeneratedSpecialScheduledDto) {
    await this.scheduleRepo.update(id, updateDto);
    return this.findOne(id);
  }

  // Delete special schedule
  async remove(id: number) {
    const schedule = await this.findOne(id);

    if (!schedule) {
      throw new BadRequestException(`Special schedule with ID ${id} not found`);
    }

    return this.scheduleRepo.remove(schedule);
  }
}
